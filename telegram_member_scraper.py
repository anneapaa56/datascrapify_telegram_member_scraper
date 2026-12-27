#!/usr/bin/env python3
"""DataScrapify Telegram Group and Channel Member Scraper."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import requests

GROUPS_URL = "https://www.datascrapify.com/api/Tool/GetTelegramGroup"
START_URL = "https://www.datascrapify.com/api/Tool/GetTelegramGroupMember"
RESULT_URL = "https://www.datascrapify.com/api/Tool/GetCampResult"


class DataScrapifyError(RuntimeError):
    """Raised when the DataScrapify API returns an error or invalid response."""


def _decode_response(response: requests.Response) -> Any:
    response.raise_for_status()
    try:
        payload = response.json()
    except requests.exceptions.JSONDecodeError:
        try:
            payload = json.loads(response.text)
        except json.JSONDecodeError as exc:
            raise DataScrapifyError(
                f"API returned non-JSON content: {response.text[:500]}"
            ) from exc

    # The API may return JSON encoded inside a JSON string.
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except json.JSONDecodeError:
            pass
    return payload


def _save_json(data: Any, output_file: str | Path) -> str:
    path = Path(output_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return str(path.resolve())


class TelegramGroupMemberScraper:
    """Client for the DataScrapify Telegram Group and Channel Member API."""

    def __init__(
        self,
        api_key: str,
        timeout: int = 60,
        verify_tls: bool = True,
    ):
        if not api_key or not api_key.strip():
            raise ValueError("API key is required. Set DATASCRAPIFY_API_KEY.")
        self.api_key = api_key.strip()
        self.timeout = timeout
        self.verify_tls = verify_tls
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "x_api_key": self.api_key,
            "User-Agent": "DataScrapify-Telegram-Group-Member-Scraper/1.0",
        })

    def _request(
        self,
        method: str,
        url: str,
        params: dict[str, Any] | None = None,
    ) -> Any:
        try:
            response = self.session.request(
                method,
                url,
                params=params,
                timeout=self.timeout,
                verify=self.verify_tls,
            )
            payload = _decode_response(response)
        except requests.RequestException as exc:
            raise DataScrapifyError(f"HTTP request failed: {exc}") from exc

        if isinstance(payload, dict):
            api_status = str(payload.get("status", "")).strip().lower()
            if api_status in {"error", "failed", "failure", "401", "403"}:
                raise DataScrapifyError(
                    payload.get("msg")
                    or payload.get("message")
                    or json.dumps(payload, ensure_ascii=False)
                )
        return payload

    def get_groups(self, telegram_number: str) -> Any:
        """Return the Telegram groups available to the registered account."""
        if not telegram_number:
            raise ValueError("telegram_number is required.")
        return self._request(
            "POST",
            GROUPS_URL,
            {"Telegram_Number": str(telegram_number)},
        )

    def start_campaign(
        self,
        camp_name: str,
        group_id: str,
        telegram_number: str,
        delay: str | int = "10",
    ) -> dict[str, Any]:
        """Start member scraping and return the API campaign response."""
        if not camp_name or not group_id or not telegram_number:
            raise ValueError(
                "camp_name, group_id and telegram_number are required."
            )
        payload = self._request(
            "POST",
            START_URL,
            {
                "camp_name": camp_name,
                "groupid": str(group_id),
                "Telegram_Number": str(telegram_number),
                "delay": str(delay),
            },
        )
        if not isinstance(payload, dict):
            raise DataScrapifyError(f"Unexpected campaign response: {payload!r}")
        process_id = payload.get("processId") or payload.get("ProcessId")
        if not process_id:
            raise DataScrapifyError(
                "Campaign response did not contain processId: "
                + json.dumps(payload, ensure_ascii=False)
            )
        return payload

    def get_campaign_result(self, process_id: str) -> Any:
        """Retrieve campaign status or final dataset using processId."""
        if not process_id:
            raise ValueError("process_id is required.")
        return self._request(
            "GET",
            RESULT_URL,
            {"processId": process_id},
        )

    def wait_for_campaign(
        self,
        process_id: str,
        poll_interval: float = 5,
        max_wait: float = 3600,
        progress_callback=None,
    ) -> Any:
        """Poll the result endpoint until the campaign reaches a terminal status."""
        started_at = time.monotonic()
        terminal_statuses = {
            "complete", "completed", "success",
            "failed", "failure", "error", "stopped",
        }

        while True:
            result = self.get_campaign_result(process_id)
            if progress_callback:
                progress_callback(result)

            if isinstance(result, dict):
                status = str(result.get("status", "")).strip().lower()
                if status in terminal_statuses:
                    if status in {"failed", "failure", "error"}:
                        raise DataScrapifyError(
                            result.get("reason_message")
                            or result.get("msg")
                            or f"Campaign failed: {result}"
                        )
                    return result

            if time.monotonic() - started_at >= max_wait:
                raise TimeoutError(
                    f"Timed out waiting for processId {process_id}. "
                    "Use get_campaign_result(process_id) to check it later."
                )
            time.sleep(max(0.5, poll_interval))

    def scrape(
        self,
        telegram_number: str,
        group_id: str,
        camp_name: str,
        delay: str | int = "10",
        poll_interval: float = 5,
        max_wait: float = 3600,
        output_file: str = "telegram_group_members.json",
        progress_callback=None,
    ) -> dict[str, Any]:
        """Run a full member campaign, retrieve records, and export JSON."""
        campaign = self.start_campaign(
            camp_name=camp_name,
            group_id=group_id,
            telegram_number=telegram_number,
            delay=delay,
        )
        process_id = str(campaign.get("processId") or campaign.get("ProcessId"))
        final_result = self.wait_for_campaign(
            process_id=process_id,
            poll_interval=poll_interval,
            max_wait=max_wait,
            progress_callback=progress_callback,
        )

        records = final_result.get("data", []) if isinstance(final_result, dict) else []
        if not isinstance(records, list):
            records = []

        saved_path = _save_json(final_result, output_file)
        return {
            "success": True,
            "process_id": process_id,
            "campaign_name": camp_name,
            "total_records": len(records) if records else int(final_result.get("total", 0) or 0),
            "output_file": saved_path,
            "data": records,
            "result": final_result,
        }


# Backwards-compatible class name from the first project version.
TelegramMemberScraper = TelegramGroupMemberScraper


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scrape Telegram group members through the DataScrapify API."
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("DATASCRAPIFY_API_KEY"),
        help="DataScrapify API key. Can also be set as DATASCRAPIFY_API_KEY.",
    )
    parser.add_argument("--timeout", type=int, default=60)

    subparsers = parser.add_subparsers(dest="command", required=True)

    groups = subparsers.add_parser("groups", help="Fetch groups for a registered Telegram account.")
    groups.add_argument("--telegram-number", required=True)
    groups.add_argument("--output", default="telegram_groups.json")

    scrape = subparsers.add_parser("scrape", help="Run a member campaign and export JSON.")
    scrape.add_argument("--telegram-number", required=True)
    scrape.add_argument("--group-id", required=True)
    scrape.add_argument("--camp-name", required=True)
    scrape.add_argument("--delay", default="10")
    scrape.add_argument("--poll-interval", type=float, default=5)
    scrape.add_argument("--max-wait", type=float, default=3600)
    scrape.add_argument("--output", default="telegram_group_members.json")

    result = subparsers.add_parser("result", help="Check an existing processId.")
    result.add_argument("--process-id", required=True)
    result.add_argument("--output", default="telegram_campaign_result.json")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if not args.api_key:
        parser.error("Set DATASCRAPIFY_API_KEY or provide --api-key.")

    client = TelegramGroupMemberScraper(
        api_key=args.api_key,
        timeout=args.timeout,
    )

    try:
        if args.command == "groups":
            data = client.get_groups(args.telegram_number)
            saved = _save_json(data, args.output)
            print(f"Groups JSON: {saved}")

        elif args.command == "scrape":
            def show_progress(data):
                if isinstance(data, dict):
                    print(
                        "Status:", data.get("status", "Pending"),
                        "| Total:", data.get("total", "pending"),
                    )

            result = client.scrape(
                telegram_number=args.telegram_number,
                group_id=args.group_id,
                camp_name=args.camp_name,
                delay=args.delay,
                poll_interval=args.poll_interval,
                max_wait=args.max_wait,
                output_file=args.output,
                progress_callback=show_progress,
            )
            print("Success:", result["success"])
            print("Process ID:", result["process_id"])
            print("Records:", result["total_records"])
            print("JSON file:", result["output_file"])

        elif args.command == "result":
            data = client.get_campaign_result(args.process_id)
            saved = _save_json(data, args.output)
            print(f"Campaign result JSON: {saved}")

        return 0
    except (DataScrapifyError, TimeoutError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
