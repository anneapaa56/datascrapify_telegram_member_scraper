<div align="center">

# Telegram Group and Channel Member Scraper

**A Python-powered Telegram Group Member Scraper that runs a DataScrapify campaign, collects member records, and exports the results to a JSON file.**

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![DataScrapify](https://img.shields.io/badge/Powered%20by-DataScrapify-00C4B3)
![Output](https://img.shields.io/badge/Output-JSON-brightgreen)

</div>

## Overview

This project provides a simple Python interface for the DataScrapify [Telegram Group and Channel Member Scraper](https://www.datascrapify.com/product/Telegram-Group-and-Channel-Member-Scraper?ref=git_anne).

Pass a registered Telegram account number, group ID, campaign name, and scraper options as parameters. The script starts a DataScrapify campaign, waits for the process to finish, retrieves the result using its `processId`, and saves the returned records to a local JSON file.

### Features

- Fetch Telegram groups linked to your registered DataScrapify Telegram account.
- Start the DataScrapify Telegram group-member campaign.
- Pass the Telegram account number and group ID as parameters.
- Configure a unique campaign name.
- Configure the request delay.
- Wait for the campaign to finish by polling its `processId`.
- Retrieve member records returned by the API.
- Export results as a formatted UTF-8 JSON file.
- Check an existing campaign by its `processId`.
- Use the scraper from the command line or import it into another Python project.

## Requirements

- Python 3.9 or later
- A DataScrapify account
- A DataScrapify API key
- A Telegram account registered with DataScrapify
- Access to the [Telegram Group and Channel Member Scraper](https://www.datascrapify.com/product/Telegram-Group-and-Channel-Member-Scraper?ref=git_anne)

## Installation

Create or enter the project directory, then install the dependency:

```bash
pip install requests
```

If the project includes a `requirements.txt` file:

```bash
pip install -r requirements.txt
```

## Configure your DataScrapify API key

1. Sign in to DataScrapify.
2. Generate your API key from [My Profile](https://www.datascrapify.com/user/myprofile).
3. Register your Telegram account at [Telegram Auth](https://www.datascrapify.com/user/TelegramAuth).

Set the API key as an environment variable. Do not commit your key to GitHub.

**Windows Command Prompt**

```cmd
set DATASCRAPIFY_API_KEY=YOUR_DATASCRAPIFY_API_KEY
```

**Windows PowerShell**

```powershell
$env:DATASCRAPIFY_API_KEY="YOUR_DATASCRAPIFY_API_KEY"
```

**Linux / macOS**

```bash
export DATASCRAPIFY_API_KEY="YOUR_DATASCRAPIFY_API_KEY"
```

You can also pass `--api-key YOUR_API_KEY` to the command.

## Usage

### Step 1 — Fetch Telegram groups

Fetch the groups associated with your registered Telegram account:

```bash
python telegram_member_scraper.py groups --telegram-number "81288"
```

Choose the required group ID from the generated `telegram_groups.json` file.

### Step 2 — Scrape group members

```bash
python telegram_member_scraper.py scrape \
  --telegram-number "81288" \
  --group-id "1228" \
  --camp-name "my_member_campaign" \
  --delay 10
```

Choose the output filename:

```bash
python telegram_member_scraper.py scrape \
  --telegram-number "81288" \
  --group-id "1228" \
  --camp-name "my_member_campaign" \
  --delay 10 \
  --output members.json
```

Set a custom polling interval and maximum wait time:

```bash
python telegram_member_scraper.py scrape \
  --telegram-number "81288" \
  --group-id "1228" \
  --camp-name "my_member_campaign" \
  --delay 10 \
  --poll-interval 5 \
  --max-wait 3600 \
  --output members.json
```

### Step 3 — Check a campaign later

If you already have a `processId`, retrieve the current campaign status or result:

```bash
python telegram_member_scraper.py result \
  --process-id "YOUR_PROCESS_ID" \
  --output campaign_result.json
```

### Command-line parameters

| Parameter | Required | Default | Description |
|---|---:|---|---|
| `--api-key` | No* | Environment variable | DataScrapify API key. |
| `groups` | Yes for group lookup | — | Fetch groups for the registered Telegram account. |
| `scrape` | Yes for member extraction | — | Start a member campaign and export its result. |
| `result` | Yes for existing process | — | Check an existing campaign by `processId`. |
| `--telegram-number` | Yes for groups/scrape | — | Telegram account number registered with DataScrapify. |
| `--group-id` | Yes for scrape | — | Group ID returned by the groups endpoint. |
| `--camp-name` | Yes for scrape | — | Unique campaign name. |
| `--delay` | No | `10` | Delay value passed to the API as a string. |
| `--poll-interval` | No | `5` seconds | Time between result checks. |
| `--max-wait` | No | `3600` seconds | Maximum time to wait for the campaign. |
| `--process-id` | Yes for result | — | Existing DataScrapify campaign process ID. |
| `--output` | No | Command-specific JSON filename | Path/name of the JSON output file. |

\* Provide the key through `DATASCRAPIFY_API_KEY` or `--api-key`.

## Use as a Python module

Import the scraper class into another Python application:

```python
import os
from telegram_member_scraper import TelegramGroupMemberScraper

scraper = TelegramGroupMemberScraper(
    os.environ["DATASCRAPIFY_API_KEY"]
)

result = scraper.scrape(
    telegram_number="81288",
    group_id="1228",
    camp_name="python_member_campaign",
    delay="10",
    poll_interval=5,
    max_wait=3600,
    output_file="members.json"
)

print("Success:", result["success"])
print("Process ID:", result["process_id"])
print("Records:", result["total_records"])
print("JSON file:", result["output_file"])
```

Fetch groups programmatically:

```python
import os
import json
from telegram_member_scraper import TelegramGroupMemberScraper

scraper = TelegramGroupMemberScraper(os.environ["DATASCRAPIFY_API_KEY"])
groups = scraper.get_groups(telegram_number="81288")

with open("telegram_groups.json", "w", encoding="utf-8") as file:
    json.dump(groups, file, ensure_ascii=False, indent=2)
```

## API request parameters

The Python wrapper sends the campaign request using the API fields documented by DataScrapify:

```json
{
  "camp_name": "my_member_campaign",
  "groupid": "1228",
  "Telegram_Number": "81288",
  "delay": "10"
}
```

The request headers are:

```http
Accept: application/json
x_api_key: YOUR_DATASCRAPIFY_API_KEY
```

The documented campaign endpoint is:

```http
POST https://www.datascrapify.com/api/Tool/GetTelegramGroupMember
```

The API returns a `processId` when the campaign is accepted. The script uses it with:

```http
GET https://www.datascrapify.com/api/Tool/GetCampResult?processId=YOUR_PROCESS_ID
```

To fetch the registered account's groups, the script calls:

```http
POST https://www.datascrapify.com/api/Tool/GetTelegramGroup?Telegram_Number=81288
```

## JSON output

After the campaign finishes, the script downloads the campaign result and writes it to a JSON file.

Example structure based on the supplied API documentation (illustrative; actual records depend on the API response):

```json
{
  "camp_name": "my_member_campaign",
  "status": "Complete",
  "total": "2",
  "data": [
    {
      "Profile_UserName": "example_user",
      "Profile_ID": "123456789",
      "Access_Hash": "example_access_hash",
      "FirstName": "Example",
      "LastName": "Member",
      "LastSeen": "1.00:00:00",
      "GroupID": ""
    }
  ]
}
```

The output file contains the result returned by DataScrapify. The script does not impose a fixed member-record schema or rename the API's fields.

## Return value

When called as a Python function, `scrape()` returns a dictionary with the following structure:

```json
{
  "success": true,
  "process_id": "DATASCRAPIFY_PROCESS_ID",
  "campaign_name": "my_member_campaign",
  "total_records": 1,
  "output_file": "/absolute/path/members.json",
  "data": [],
  "result": {}
}
```

- `success`: Whether the campaign completed and its result was retrieved.
- `process_id`: DataScrapify campaign process identifier.
- `campaign_name`: Campaign name passed to the API.
- `total_records`: Number of records returned (uses the API total if the data array is empty).
- `output_file`: Absolute path to the saved JSON file.
- `data`: Member records returned in the API's `data` array.
- `result`: Complete result object returned by the API.

## How it works

1. Read the DataScrapify API key from the environment or command line.
2. Fetch groups if the `groups` command is selected.
3. Build the member campaign request using the supplied parameters.
4. Start the campaign through `GetTelegramGroupMember`.
5. Read the returned `processId`.
6. Poll `GetCampResult` until the campaign reaches a terminal status.
7. Save the returned result as a UTF-8 JSON file.

## Troubleshooting

**Missing API key**

Make sure `DATASCRAPIFY_API_KEY` is set in the terminal or pass `--api-key`.

**Telegram account is not registered**

Register the Telegram account from the DataScrapify [Telegram Auth page](https://www.datascrapify.com/user/TelegramAuth).

**Campaign request failed**

Check that the Telegram account number, group ID, campaign name, delay, and API key are valid.

**Campaign timed out**

The script stops polling after `--max-wait`. Use the `result` command with the same `processId` to check again later.

**Empty JSON output**

An empty `data` array means the API did not return member records for that result. Verify the group ID and review the campaign status/result.

**API or permission error**

Confirm that your DataScrapify account can access the product and that your API key is valid.

## Responsible use

Use this scraper only for groups you are authorized to access and for lawful purposes. Follow Telegram's terms, DataScrapify's terms, applicable privacy and data-protection laws, and your organization's data-handling requirements. Do not use collected member information for unsolicited messaging, harassment, or other unauthorized purposes. Protect API keys and exported personal data.

## DataScrapify product

This Python project uses:

[Telegram Group and Channel Member Scraper](https://www.datascrapify.com/product/Telegram-Group-and-Channel-Member-Scraper?ref=git_anne)

For product access, API availability, and account requirements, refer to the DataScrapify product and account pages.

## License

Add the license that applies to this repository. If you choose the MIT License, include the full MIT License text in a `LICENSE` file.
