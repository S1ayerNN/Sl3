"""HTTP client for communicating with MyAstro backend API."""

from typing import Optional

import httpx

from bot.config import bot_settings


class MyAstroAPI:
    """Client for MyAstro backend API."""

    def __init__(self):
        self.base_url = bot_settings.API_BASE_URL
        self.client = httpx.AsyncClient(timeout=30.0)

    async def auth_telegram(
        self,
        telegram_id: int,
        first_name: str,
        auth_date: int,
        hash_value: str,
        last_name: str = None,
        username: str = None,
        photo_url: str = None,
        registration_data: dict = None,
    ) -> dict:
        """Authenticate user via Telegram."""
        payload = {
            "auth_data": {
                "id": telegram_id,
                "first_name": first_name,
                "last_name": last_name,
                "username": username,
                "photo_url": photo_url,
                "auth_date": auth_date,
                "hash": hash_value,
            }
        }
        if registration_data:
            payload["registration_data"] = registration_data

        response = await self.client.post(
            f"{self.base_url}/auth/telegram", json=payload
        )
        response.raise_for_status()
        return response.json()

    async def get_profile(self, token: str) -> dict:
        """Get user profile."""
        response = await self.client.get(
            f"{self.base_url}/profile/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        response.raise_for_status()
        return response.json()

    async def generate_horoscope(self, token: str) -> dict:
        """Generate daily horoscope."""
        response = await self.client.post(
            f"{self.base_url}/horoscope/generate",
            headers={"Authorization": f"Bearer {token}"},
        )
        response.raise_for_status()
        return response.json()

    async def get_today_horoscope(self, token: str) -> Optional[dict]:
        """Get today's horoscope if exists."""
        response = await self.client.get(
            f"{self.base_url}/horoscope/today",
            headers={"Authorization": f"Bearer {token}"},
        )
        response.raise_for_status()
        return response.json()

    async def submit_feedback(
        self, token: str, horoscope_id: str, feedback: str
    ) -> dict:
        """Submit feedback for a horoscope."""
        response = await self.client.post(
            f"{self.base_url}/horoscope/{horoscope_id}/feedback",
            headers={"Authorization": f"Bearer {token}"},
            json={"feedback": feedback},
        )
        response.raise_for_status()
        return response.json()

    async def get_history(self, token: str) -> dict:
        """Get horoscope history."""
        response = await self.client.get(
            f"{self.base_url}/horoscope/history",
            headers={"Authorization": f"Bearer {token}"},
        )
        response.raise_for_status()
        return response.json()

    async def get_completeness(self, token: str) -> dict:
        """Get profile completeness hints."""
        response = await self.client.get(
            f"{self.base_url}/profile/completeness",
            headers={"Authorization": f"Bearer {token}"},
        )
        response.raise_for_status()
        return response.json()

    async def close(self):
        await self.client.aclose()


api = MyAstroAPI()
