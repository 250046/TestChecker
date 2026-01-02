import httpx
from config import SUPABASE_URL, SUPABASE_KEY

headers = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation"
}

BASE_URL = f"{SUPABASE_URL}/rest/v1"

async def init_db():
    pass

async def close_db():
    pass

# User functions
async def get_user(user_id: int):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/users?id=eq.{user_id}&select=*",
            headers=headers
        )
        data = response.json()
        return data[0] if data else None

async def create_user(user_id: int, full_name: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/users",
            headers={**headers, "Prefer": "resolution=merge-duplicates,return=representation"},
            json={"id": user_id, "full_name": full_name}
        )
        return response.json()

# Test functions
async def get_test_by_code(test_code: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/tests?test_code=eq.{test_code}&select=*",
            headers=headers
        )
        data = response.json()
        return data[0] if data else None

async def get_test_by_id(test_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/tests?id=eq.{test_id}&select=*",
            headers=headers
        )
        data = response.json()
        return data[0] if data else None

async def create_test(test_code: str, test_name: str, correct_answers: list):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/tests",
            headers=headers,
            json={
                "test_code": test_code,
                "test_name": test_name,
                "correct_answers": correct_answers
            }
        )
        data = response.json()
        return data[0] if data else None

async def get_latest_test():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/tests?select=*&order=created_at.desc&limit=1",
            headers=headers
        )
        data = response.json()
        return data[0] if data else None

async def get_all_tests():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/tests?select=*,test_points(points)&order=created_at.desc",
            headers=headers
        )
        return response.json()

async def delete_test(test_id: str):
    async with httpx.AsyncClient() as client:
        # Delete related results first
        await client.delete(
            f"{BASE_URL}/results?test_id=eq.{test_id}",
            headers=headers
        )
        # Delete points
        await client.delete(
            f"{BASE_URL}/test_points?test_id=eq.{test_id}",
            headers=headers
        )
        # Delete test
        response = await client.delete(
            f"{BASE_URL}/tests?id=eq.{test_id}",
            headers=headers
        )
        return response.status_code == 204 or response.status_code == 200

async def update_test(test_id: str, test_name: str = None, correct_answers: list = None):
    async with httpx.AsyncClient() as client:
        data = {}
        if test_name:
            data["test_name"] = test_name
        if correct_answers:
            data["correct_answers"] = correct_answers
        
        response = await client.patch(
            f"{BASE_URL}/tests?id=eq.{test_id}",
            headers=headers,
            json=data
        )
        return response.json()

# Points functions
async def add_test_points(test_id: str, points: list):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/test_points",
            headers={**headers, "Prefer": "resolution=merge-duplicates,return=representation"},
            json={"test_id": test_id, "points": points}
        )
        return response.json()

async def get_test_points(test_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/test_points?test_id=eq.{test_id}&select=*",
            headers=headers
        )
        data = response.json()
        return data[0] if data else None

# Results functions
async def has_submitted(user_id: int, test_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/results?user_id=eq.{user_id}&test_id=eq.{test_id}&select=id",
            headers=headers
        )
        data = response.json()
        return len(data) > 0

async def save_result(user_id: int, test_id: str, score: int):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/results",
            headers=headers,
            json={"user_id": user_id, "test_id": test_id, "score": score}
        )
        return response.json()

async def get_statistics():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/results?select=*,users(full_name),tests(test_name)&order=submitted_at.desc&limit=50",
            headers=headers
        )
        return response.json()
