from supabase import create_client, Client
import os
from dotenv import load_dotenv

load_dotenv()


_client: Client | None = None


def get_supabase() -> Client:
    global _client
    if _client is None:
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise RuntimeError("Missing SUPABASE_URL or SUPABASE_KEY")
        _client = create_client(url, key)
    return _client


if __name__ == "__main__":
    try:
        client = get_supabase()
        # Minimal sanity check
        print("Supabase client created:", isinstance(client, Client))

        # Optional: if you have a table to ping, uncomment:
        # resp = client.table("your_table").select("*").limit(1).execute()
        # print("Table select OK:", bool(resp.data))

    except Exception as e:
        print("Failed to initialize Supabase client:", e)
