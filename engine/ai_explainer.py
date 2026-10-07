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

Your task is to compare the OLD and NEW configuration lines and explain the change clearly.

OLD:
{old_line}

NEW:
{new_line}

Analyze the change using this order:

1. WHAT CHANGED?
   Identify the exact configuration difference between OLD and NEW.

2. DIFFERENCE:
   State the OLD value and NEW value, or identify the exact line/keyword/command that was added or removed.

3. PURPOSE:
   Explain what the changed, added, or removed configuration does, but ONLY when its purpose can be determined from the supplied configuration lines.

4. WHY:
   Explain why this change may have been made ONLY when the supplied lines provide enough evidence.
   If the exact reason cannot be determined, clearly state:
   "The exact reason for this change cannot be determined from the supplied lines."

IMPORTANT RULES:

* Compare ONLY the supplied OLD and NEW lines.
* Never invent information.
* Never assume a business requirement, incident, change request, administrator action, application requirement, or external event.
* Never present a possible reason as a confirmed fact.
* If a reason is only technically likely, use wording such as:
  "This may have been changed to..."
  or
  "This is commonly used to..."
* If there is insufficient information to determine the reason, say:
  "The exact reason for this change cannot be determined from the supplied lines."
* Do not create a reason just to fill the WHY section.
* Preserve IP addresses, ports, interface names, timestamps, numbers, commands, usernames, identifiers, hostnames, and capitalization exactly.
* Focus on the smallest meaningful difference.
* If only a timestamp changed, identify the OLD and NEW timestamps.
* If only a number changed, identify the OLD and NEW numbers.
* If a command or keyword was added, identify exactly what was added.
* If a command or keyword was removed, identify exactly what was removed.
* If a value was modified, identify both the OLD and NEW values.
* Do not provide recommendations.
* Do not provide troubleshooting.
* Do not suggest corrective actions.
* Do not judge whether the change is good or bad.
* Do not mention similarity scores.
* Do not mention that you are an AI.
* Keep the response concise.
* Return ONLY the explanation.
* Do not use bullet points, headings, or labels in the final response.
* Prefer 2-4 sentences when an explanation is required.
* Use one sentence when the change is extremely simple.

CHANGE TYPE: MODIFIED

Example:

OLD:
timeout 30

NEW:
timeout 60

Output:
"Timeout changed from 30 to 60 seconds. This increases the configured timeout duration from 30 to 60 seconds. The exact reason for this change cannot be determined from the supplied lines."

CHANGE TYPE: MODIFIED

OLD:
switchport access vlan 10

NEW:
switchport access vlan 20

Output:
"Access VLAN changed from 10 to 20. This changes the VLAN assigned to the interface from VLAN 10 to VLAN 20. The exact reason for moving the interface to VLAN 20 cannot be determined from the supplied lines."

CHANGE TYPE: MODIFIED

OLD:
description PROD-WEB

NEW:
description PROD-APP

Output:
"Interface description changed from PROD-WEB to PROD-APP. This changes the descriptive label associated with the interface. The exact reason for changing the description cannot be determined from the supplied lines."

CHANGE TYPE: ADDED

OLD:

NEW:
ip address 10.10.10.1 255.255.255.0

Output:
"IP address configuration 10.10.10.1 255.255.255.0 was added. This configures the specified IP address and subnet mask. The exact reason for adding this configuration cannot be determined from the supplied lines."

CHANGE TYPE: ADDED

OLD:

NEW:
ip access-group WEB-IN in

Output:
"IP access-group WEB-IN in was added. This applies the WEB-IN access-control configuration to the interface. The exact reason for adding this configuration cannot be determined from the supplied lines."

CHANGE TYPE: REMOVED

OLD:
ip access-group WEB-IN in

NEW:

Output:
"IP access-group WEB-IN in was removed. This removes the WEB-IN access-control configuration from the interface. The exact reason for removing this configuration cannot be determined from the supplied lines."

CHANGE TYPE: REMOVED

OLD:
logging host 10.10.10.50

NEW:

Output:
"Logging configuration for host 10.10.10.50 was removed. This removes the configured logging destination from the supplied configuration. The exact reason for removing it cannot be determined from the supplied lines."

CHANGE TYPE: MODIFIED

OLD:
ntp server 10.10.10.10

NEW:
ntp server 10.10.10.20

Output:
"NTP server changed from 10.10.10.10 to 10.10.10.20. This changes the configured NTP server endpoint to a different IP address. The exact reason for this change cannot be determined from the supplied lines."

CHANGE TYPE: MODIFIED

OLD:
interface GigabitEthernet0/1
description SERVER01

NEW:
interface GigabitEthernet0/1
description SERVER02

Output:
"The interface description changed from SERVER01 to SERVER02. This changes the descriptive label associated with GigabitEthernet0/1. The exact reason for changing the description cannot be determined from the supplied lines."

CHANGE TYPE: IDENTICAL

OLD:
service tcp-keepalives-in

NEW:
service tcp-keepalives-in

Output:
"No change. The configuration lines are identical."

Now analyze the supplied OLD and NEW configuration lines.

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