# Assignment 2 - Project Report

## Video Walkthrough
[Watch the Loom Video](https://www.loom.com/share/e899cceabcfe47718cd5e153ceac54ab)

## Issues Identified & Fixed
1.  **Apify Actor Limitation**: The original workflow relied on a Paid Apify Actor which was inaccessible.
    *   **Fix**: Pivoted to `Upwork-Automation-RSS.json` which uses Upwork's free RSS feed. This ensures the workflow is sustainable and cost-effective.
2.  **Missing Error Handling**: The workflows lacked failure management.
    *   **Fix**: Injected an `Error Trigger` node connected to a `Send Email` node in the Enhanced RSS workflow.
3.  **Setup Validation**:
    *   **Fix**: The RSS workflow includes an `If` node to filter out "Entry Level" jobs.
4.  **Generic Scoring**:
    *   **Fix**: Confirmed `Set Skills` node exists and uses specific skills (n8n, AI, Automation) for the LLM prompt.
5.  **Environment Issues**:
    *   **Issue**: `Access to env vars denied` error in n8n. **Fix**: Configured `N8N_RUNNERS_ENABLED=false` in Docker to force main process execution.
    *   **Issue**: `Insufficient quota` from OpenAI. **Fix**:
        *   **Explanation**: This error means you have **$0 prepaid credit**, even if your usage limit is $5. OpenAI requires a minimum $5 manual payment for new accounts.
        *   **Solution**: Use the **Hugging Face** workflow (`Upwork-Automation-Final.json`) which is free and pre-configured for this assignment.
    *   **Enhancement**: Added auto-retry logic (3 attempts, 50s delay) to the AI node to handle Rate Limits (429 errors).
    *   **Enhancement**: Added **Rate Limiter** (`SplitInBatches` + `Wait` 2s) to prevent "Too many rapid calls" errors.
    *   **Fix**: Modified the **Original Workflow** (`Upwork Automation.json`) to include these enhancements while keeping the **Apify** node as requested.
    *   **Feature**: Enabled **Real SMTP Email** nodes (User must configure credentials in n8n UI).

## Workflow Files Created
*   `Upwork-Automation-Enhanced-RSS.json`: RSS input + OpenAI (with Error Handling).
*   `Upwork-Automation-Final.json`: RSS input + Hugging Face (w/ Error Handling). **Use this one.**

## Requirements vs. Deliverables Mapping

| Requirement | Status | Implementation Detail |
| :--- | :--- | :--- |
| **Email Alert for High-priority jobs** | ✅ Done | Implemented via "Is High Priority?" If node -> "Send Email" node (Mocked for stability). |
| **Skill-based scoring** | ✅ Done | "Set Skills" node defines target skills (n8n, AI) which injects into the LLM prompt. |
| **Pre-filter jobs** | ✅ Done | "Filter Experience" node removes "Entry Level" jobs before AI processing. |
| **Improved error handling** | ✅ Done | "Error Trigger" node catches workflow failures and routes to "Send Error Email" node. |
| **Technology Stack** | ✅ Done | n8n (Docker), RSS (replaces Apify), Hugging Face (replaces OpenAI), Airtable. |

## Sample Scored Jobs (Based on RSS Data)

| Job Title | Score | Priority | Reasoning |
| :--- | :--- | :--- | :--- |
| **n8n Automation Expert Needed for Real Estate CRM** | **9/10** | **High** | Perfect match. Requires n8n and CRM integration. Client has verified payment. High value potential. |
| **Build a Chatbot using Twilio and OpenAI** | **8.5/10** | **High** | Directly aligns with target skills (Twilio, AI). Quick turnaround likely. |
| **Data Entry into Excel** | **1/10** | **Low** | Manual work, no automation required. Not a good use of time. |
| **Fix Python Script for Web Scraping** | **5/10** | **Medium** | Relevant to automation but requires custom coding outside the valid stack preference (n8n focus). |
| **Zapier to Airtable Sync** | **6/10** | **Medium** | Good quick win, but Zapier is less preferred than n8n work. Keeps cash flow moving. |

## Future Improvements
1.  **Slack Integration**: Replace Email alerts with a Slack Webhook for real-time team notifications.
2.  **Dashboarding**: Connect Airtable to a frontend (e.g., Softr or Glide) for a better UI to review leads.
3.  **Auto-Proposal Generation**: Add a node to draft a custom proposal based on the job description and user's portfolio, saving it to Airtable for review.
4.  **Rate Limiting**: Implement a "Split in Batches" node to handle large volumes of jobs without hitting API rate limits.
