
import os
import requests


class OllamaExplainer:
    """
    Generate explanations for network device configuration changes
    using a locally running Ollama model.
    """

    def __init__(
        self,
        base_url=None,
        model=None,
        timeout=120
    ):
        self.base_url = (
            base_url
            or os.getenv(
                "OLLAMA_URL",
                "http://localhost:11434"
            )
        ).rstrip("/")

        self.model = (
            model
            or os.getenv(
                "OLLAMA_MODEL",
                "llama3.2:3b"
            )
        )

        self.timeout = timeout

    # =====================================================
    # CHECK OLLAMA CONNECTION
    # =====================================================

    def check_connection(self):
        """
        Check whether Ollama is running and accessible.
        """

        try:
            response = requests.get(
                f"{self.base_url}/api/version",
                timeout=10
            )

            response.raise_for_status()

            return True, response.json()

        except requests.exceptions.ConnectionError:
            return False, (
                "Ollama is not running. "
                "Start Ollama and try again."
            )

        except requests.exceptions.RequestException as e:
            return False, str(e)

    # =====================================================
    # CHECK MODEL
    # =====================================================

    def check_model(self):
        """
        Check whether the configured model is installed.

        Supports exact model names and matching model names
        with tags.
        """

        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=10
            )

            response.raise_for_status()

            data = response.json()

            models = [
                item.get("name", "")
                for item in data.get("models", [])
            ]

            # Exact model match
            if self.model in models:
                return True, models

            # Match model names with different tags
            for installed in models:
                if (
                    installed.split(":")[0]
                    == self.model.split(":")[0]
                ):
                    self.model = installed
                    return True, models

            return False, models

        except requests.exceptions.ConnectionError:
            return False, "Cannot connect to Ollama."

        except requests.exceptions.RequestException as e:
            return False, str(e)

    # =====================================================
    # BUILD EXPLANATION PROMPT
    # =====================================================

    def _build_prompt(
        self,
        old_line,
        new_line,
        status
    ):
        """
        Create the configuration comparison prompt.
        """

        old_line = (
            str(old_line)
            if old_line is not None
            else ""
        )

        new_line = (
            str(new_line)
            if new_line is not None
            else ""
        )

        status = str(status).strip().lower()

        # Handle unchanged lines without calling Ollama.
        if (
            status in ("equal", "unchanged", "identical")
            or old_line == new_line
        ):
            return None

        prompt = f"""
You are an expert network device configuration comparison assistant.

Compare ONLY the OLD and NEW configuration lines supplied below.

OLD:
{old_line}

NEW:
{new_line}

CHANGE TYPE:
{status}

Explain the change accurately and concisely.

Follow these rules:

1. Identify the exact difference between OLD and NEW.

2. For a modified value, state both the OLD value and NEW value.

3. For an added configuration, identify exactly what was added.

4. For a removed configuration, identify exactly what was removed.

5. Explain the technical purpose of the configuration only when
   its purpose can reasonably be determined from the supplied lines.

6. Explain why the change may have been made only when the
   supplied lines provide sufficient evidence.

7. If the exact reason cannot be determined, state:
   "The exact reason for this change cannot be determined
   from the supplied lines."

8. Never invent information or assume a business requirement,
   incident, change request, administrator action, or external event.

9. Never present a possible reason as a confirmed fact.

10. If a reason is only technically plausible, clearly qualify it
    with wording such as "This may have been changed to..."
    Do not add speculative reasons just to fill the explanation.

11. Preserve IP addresses, ports, interface names, timestamps,
    numbers, commands, usernames, identifiers, hostnames, and
    capitalization exactly.

12. Focus on the smallest meaningful difference.

13. If only a timestamp changed, identify both timestamps.

14. If only a number changed, identify both numbers.

15. Do not provide recommendations, troubleshooting, corrective
    actions, or judgments about whether the change is good or bad.

16. Do not mention similarity scores or that you are an AI.

17. Return ONLY the explanation, without headings, bullet points,
    or labels.

18. Prefer 2-4 sentences when an explanation is required.
    Use one sentence for a very simple change.

Examples:

OLD:
timeout 30

NEW:
timeout 60

Expected explanation:
Timeout changed from 30 to 60. The configured timeout duration
increased from 30 to 60. The exact reason for this change cannot
be determined from the supplied lines.

OLD:

NEW:
ip address 10.10.10.1 255.255.255.0

Expected explanation:
IP address configuration 10.10.10.1 255.255.255.0 was added.
The exact reason for adding this configuration cannot be
determined from the supplied lines.

OLD:
ip access-group WEB-IN in

NEW:

Expected explanation:
IP access-group WEB-IN in was removed. The exact reason for
removing this configuration cannot be determined from the
supplied lines.

OLD:
service tcp-keepalives-in

NEW:
service tcp-keepalives-in

Expected explanation:
No change. The configuration lines are identical.

Now analyze the supplied configuration lines.
Return ONLY the explanation.
"""

        return prompt.strip()

    # =====================================================
    # GENERATE EXPLANATION
    # =====================================================

    def explain(
        self,
        old_line,
        new_line,
        status
    ):
        """
        Generate an explanation for one comparison result.

        This method should be called by app.py only when
        Generate AI Explanations is checked.
        """

        prompt = self._build_prompt(
            old_line,
            new_line,
            status
        )

        # Identical lines do not require an AI request.
        if prompt is None:
            return (
                "No change. The configuration lines "
                "are identical."
            )

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_ctx": 4096,
                "num_predict": 180
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout
            )

            if response.status_code == 404:
                return (
                    "Ollama API endpoint /api/generate "
                    "was not found. Verify that Ollama "
                    f"is running on {self.base_url}."
                )

            response.raise_for_status()

            data = response.json()

            explanation = str(
                data.get("response", "")
            ).strip()

            if not explanation:
                return (
                    "Ollama returned an empty explanation."
                )

            return explanation

        except requests.exceptions.ConnectionError:
            return (
                "Cannot connect to Ollama. "
                "Start Ollama and verify "
                f"{self.base_url}."
            )

        except requests.exceptions.Timeout:
            return "Ollama request timed out."

        except requests.exceptions.HTTPError as e:
            try:
                detail = response.text[:300]
            except Exception:
                detail = str(e)

            return f"Ollama HTTP error: {detail}"

        except requests.exceptions.RequestException as e:
            return f"Ollama request failed: {str(e)}"

        except (ValueError, TypeError) as e:
            return f"Invalid response from Ollama: {str(e)}"

        except Exception as e:
            return f"Ollama error: {str(e)}"
