from github import Github
from app.review_memory import save_review
import os

g = Github(os.getenv("GITHUB_TOKEN"))


def post_review_comments(repo_name, pr_number, commit_id, comments):

    print("🚀 Entered post_review_comments")
    print("🔥 VERSION 2 DEBUG ACTIVE")

    print("📦 Getting repo")
    repo = g.get_repo(repo_name)
    print("📥 Getting PR")
    pr = repo.get_pull(pr_number)

    print("✅ Repo and PR loaded")
    commit_id = pr.head.sha

    print("📋 About to iterate comments")
    print(type(comments))
    print(len(comments))

    for index, c in comments:

        print("🔍 Processing comment")
        print(c)

        try:

            comment_body = f"[{c['severity'].upper()}] {c['comment']}"

            line = c.get("line")

            # --------------------------------
            # Case 1 → Inline PR Comment
            # Format: "file.py:15"
            # --------------------------------
            if isinstance(line, str) and ":" in line:
                print("✅ Valid inline comment format")

                file_path, line_no = line.split(":")
                print(f"File: {file_path}")
                print(f"Line No: {line_no}")
                line_no = int(line_no)

                if line_no <= 0:
                    continue
                
                print(f"Posting inline comment: {file_path}:{line_no}")
                pr.create_review_comment(
                    body=comment_body,
                    commit=commit_id,
                    path=file_path,
                    line=line_no
                )

                print("✅ Inline comment posted")
                print("💾 Saving review")
                save_review(
    developer="unknown",
    repo_name=repo_name,
    pr_number=pr_number,
    severity=c["severity"],
    comment=c["comment"],
    file_path=file_path,
    line_number=line_no
)

            # --------------------------------
            # Case 2 → General PR Comment
            # --------------------------------
            else:

                pr.create_issue_comment(comment_body)

                print("📝 General comment posted")
                save_review(
    developer="unknown",
    repo_name=repo_name,
    pr_number=pr_number,
    severity=c["severity"],
    comment=c["comment"],
    file_path="general",
    line_number=0
)
                

        except Exception as e:

            print(f"💥 OUTER ERROR: {e}")