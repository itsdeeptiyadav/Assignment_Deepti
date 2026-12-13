import requests
import matplotlib.pyplot as plt
import os
from dotenv import load_dotenv
load_dotenv()
API_URL = "https://api.mockapi.com/students"
API_KEY = os.getenv("MOCKAPI_KEY")
HEADERS = {
    "x-api-key": API_KEY,
    "Accept": "application/json"
}
def fetch_students(url):
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=10
    )

    response.raise_for_status()

    result = response.json()
    if isinstance(result, dict):
        result = result.get("data", [])

    return result

def clean(students):
    valid = []

    for student in students:
        name = student.get("name")
        score = student.get("score")

        if (
            isinstance(name, str)
            and name.strip()
            and isinstance(score, (int, float))
            and not isinstance(score, bool)
        ):
            valid.append((name, score))

    return valid

def average(scores):
    return sum(scores) / len(scores) if scores else 0

def plot(records, avg):

    names = [name for name, score in records]
    scores = [score for name, score in records]

    plt.figure(figsize=(10, 5))

    plt.bar(names, scores, color="steelblue")

    plt.axhline(
        avg,
        color="crimson",
        linestyle="--",
        label=f"Average: {avg:.2f}"
    )

    plt.xlabel("Student")
    plt.ylabel("Test Score")
    plt.title("Student Test Scores")

    plt.xticks(rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()

    plt.show()
def main():

    if not API_KEY:
        print("API key missing. Check your .env file.")
        return

    try:
        raw = fetch_students(API_URL)

    except requests.RequestException as e:
        print("API request failed:", e)
        return

    if not isinstance(raw, list):
        print("Unexpected API response. Expected a list.")
        return

    records = clean(raw)

    if not records:
        print("No valid student records found.")
        return

    scores = [score for name, score in records]

    avg = average(scores)

    print("\nSTUDENT TEST SCORE REPORT")
    print("-------------------------")

    for name, score in records:
        print(f"{name}: {score}")

    print("-------------------------")
    print(f"Total Students: {len(records)}")
    print(f"Average Score: {avg:.2f}")

    plot(records, avg)


if __name__ == "__main__":
    main()
