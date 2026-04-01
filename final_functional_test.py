import os
import json
import main

def test_save():
    main.SESSION_FILE = "final_test/session.json"
    os.makedirs(os.path.dirname(main.SESSION_FILE), exist_ok=True)
    main.session_store = {"final": "success"}
    main.save_session_store()

    assert os.path.exists(main.SESSION_FILE)
    with open(main.SESSION_FILE, "r") as f:
        data = json.load(f)
        assert data == {"final": "success"}
    print("Final functional test passed!")

if __name__ == "__main__":
    test_save()
