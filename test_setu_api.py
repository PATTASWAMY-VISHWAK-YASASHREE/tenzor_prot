import asyncio
from services.integrations.setu import verify_pan, SetuClientError

async def main():
    test_pan = "ABCDE1234E"
    print(f"Testing Setu PAN Verification Sandbox API for PAN: {test_pan}")
    
    try:
        payload = await verify_pan(test_pan)
        print("\n--- Success ---")
        print("Mapped Internal Event Schema:")
        print(payload.model_dump_json(indent=2))
    except SetuClientError as e:
        print("\n--- API Request Failed ---")
        print(str(e))
    except Exception as e:
        print("\n--- Unexpected Error ---")
        print(type(e), str(e))

if __name__ == "__main__":
    asyncio.run(main())
