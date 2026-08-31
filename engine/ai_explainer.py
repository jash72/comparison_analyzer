import os
import requests


class OllamaExplainer:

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
    # CHECK OLLAMA
    # =====================================================

    def check_connection(self):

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

        try:

            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=10
            )

            response.raise_for_status()

            data = response.json()

            models = [
                model.get("name", "")
                for model in data.get("models", [])
            ]

            # Exact model
            if self.model in models:

                return True, models

            # Some Ollama names may include tags
            for installed in models:

                if (
                    installed.split(":")[0]
                    == self.model.split(":")[0]
                ):

                    self.model = installed

                    return True, models

            return False, models

        except requests.exceptions.ConnectionError:

            return False, (
                "Cannot connect to Ollama."
            )

        except requests.exceptions.RequestException as e:

            return False, str(e)


    # =====================================================
    # EXPLAIN
    # =====================================================

    def explain(
        self,
        old_line,
        new_line,
        status
    ):

        # -------------------------------------------------
        # Equal lines do not need AI
        # -------------------------------------------------

        if status == "Equal":

            return "No change. The configuration lines are identical."


        old_line = (
            str(old_line)
            if old_line is not None
            else "[No old value]"
        )

        new_line = (
            str(new_line)
            if new_line is not None
            else "[No new value]"
        )


        # -------------------------------------------------
        # Prompt
        # -------------------------------------------------
        prompt = f"""
        You are an expert network device configuration comparison assistant.

        Compare the following two configuration lines and explain exactly what changed.

        OLD:
        {old_line}

        NEW:
        {new_line}

        Rules:

        - Compare only the two supplied lines.
        - Never invent information.
        - Never assume the meaning of an undocumented value.
        - If both lines are identical, say:
        No change. The configuration lines are identical.
        - If OLD is empty, say that the NEW configuration line was added.
        - If NEW is empty, say that the OLD configuration line was removed.
        - If values changed, mention the old value and new value.
        - Preserve IP addresses, ports, interface names, timestamps, numbers,
        commands, usernames, identifiers, and capitalization exactly.
        - Focus on the smallest meaningful difference.
        - If only a timestamp changed, say that the timestamp changed and provide
        the old and new timestamps.
        - If only a number changed, provide the old and new numbers.
        - If a command or keyword was added or removed, identify it.
        - Do not provide recommendations.
        - Do not provide troubleshooting.
        - Do not explain possible causes.
        - Do not judge whether the change is good or bad.
        - Do not mention similarity scores.
        - Do not mention that you are an AI.
        - Use one short sentence whenever possible.
        - Return ONLY the explanation.

        Examples:

        OLD: timeout 30
        NEW: timeout 60

        Output:
        Timeout changed from 30 to 60 seconds.

        OLD: hostname ROUTER-01
        NEW: hostname ROUTER-02

        Output:
        Hostname changed from ROUTER-01 to ROUTER-02.

        OLD: service tcp-keepalives-in
        NEW: service tcp-keepalives-in

        Output:
        No change. The configuration lines are identical.

        OLD: interface GigabitEthernet0/1
        NEW:

        Output:
        The interface GigabitEthernet0/1 configuration line was removed.

        OLD:
        NEW: ip address 10.10.10.1 255.255.255.0

        Output:
        The IP address configuration 10.10.10.1 255.255.255.0 was added.

        Now analyze the supplied OLD and NEW lines.

        Return ONLY the explanation.
        """


        # -------------------------------------------------
        # Ollama request
        # -------------------------------------------------

        payload = {

            "model": self.model,

            "prompt": prompt,

            "stream": False,

            "options": {

                "temperature": 0.1,

                "num_ctx": 4096,

                "num_predict": 120

            }

        }


        try:

            response = requests.post(

                f"{self.base_url}/api/generate",

                json=payload,

                timeout=self.timeout

            )


            # ------------------------------------------------
            # Helpful 404 message
            # ------------------------------------------------

            if response.status_code == 404:

                return (
                    "Ollama API endpoint /api/generate was not found. "
                    "Verify that Ollama is running on "
                    f"{self.base_url}."
                )


            response.raise_for_status()


            data = response.json()


            explanation = (
                data.get("response", "")
                .strip()
            )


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

            return (
                "Ollama request timed out."
            )


        except requests.exceptions.HTTPError as e:

            try:

                detail = response.text[:300]

            except Exception:

                detail = str(e)

            return (
                f"Ollama HTTP error: {detail}"
            )


        except Exception as e:

            return (
                f"Ollama error: {str(e)}"
            )