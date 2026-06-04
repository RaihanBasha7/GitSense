from fastapi import APIRouter, Request
from app.github_service import get_pr_diff
from app.llm_reviewer import review_code
from app.github_commenter import post_review_comments
from app.behavior_tracker import detect_fixed_reviews
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/webhook")
async def github_webhook(request: Request):
    payload = await request.json()

    event = request.headers.get("X-GitHub-Event")
    if event != "pull_request":
        return {"status": "ignored"}

    if payload.get("action") in ["opened", "synchronize", "reopened"]:
        pr_number = payload["pull_request"]["number"]
        repo_name = payload["repository"]["full_name"]
        commit_id = payload["pull_request"]["head"]["sha"]

        try:
            diff, valid_lines = get_pr_diff(repo_name, pr_number)
            detect_fixed_reviews(
    repo_name,
    pr_number,
    diff
)

            review = review_code(diff[:3000])

            print("\n🤖 AI REVIEW:\n", review)

            # ✅ POST TO GITHUB
            print("🚀 About to post comments")
            print(type(review))
            print(review)
            if isinstance(review, list):

                print("🔥 Calling post_review_comments")

                post_review_comments(
                    repo_name,
                    pr_number,
                    commit_id,
                    review
                )

                print("🔥 Finished post_review_comments")

            return {"status": "review posted"}

        except Exception as e:
            return {"status": "error", "message": str(e)}

    return {"status": "ok"}