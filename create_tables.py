import httpx
import asyncio

SUPABASE_URL = "https://gwvsomlwynmomshbwsmh.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imd3dnNvbWx3eW5tb21zaGJ3c21oIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2NzM0ODU1NCwiZXhwIjoyMDgyOTI0NTU0fQ.YoNQhRqPMPba1qlUZbaT_ZQXd8esXIpl7_OnFiHhoAQ"

async def create_tables():
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json"
    }
    
    sql = """
    CREATE TABLE IF NOT EXISTS users (
        id BIGINT PRIMARY KEY,
        full_name TEXT NOT NULL,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS tests (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        test_code TEXT UNIQUE NOT NULL,
        test_name TEXT NOT NULL,
        correct_answers TEXT[] NOT NULL,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS test_points (
        test_id UUID PRIMARY KEY,
        points INTEGER[] NOT NULL
    );

    CREATE TABLE IF NOT EXISTS results (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id BIGINT,
        test_id UUID,
        score INTEGER NOT NULL,
        submitted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        UNIQUE (user_id, test_id)
    );
    """
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{SUPABASE_URL}/rest/v1/rpc/exec_sql",
            headers=headers,
            json={"query": sql}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")

if __name__ == "__main__":
    asyncio.run(create_tables())
