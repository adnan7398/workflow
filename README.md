# Upwork Automation Workflow

This project deploys and enhances an n8n workflow to automate Upwork job scraping, AI scoring, and Airtable integration.

## Setup Instructions

### Prerequisites
- Docker & Docker Compose
- API Keys for:
  - Apify (Upwork Scraper)
  - OpenAI (GPT-4o)
  - Airtable

### Installation

1.  **Clone the repository** (if applicable) or navigate to the project directory.

2.  **Configure Environment**
    Copy `.env.example` to `.env` and fill in your details (optional if configuring directly in n8n UI).
    ```bash
    cp .env.example .env
    ```

3.  **Start n8n**
    Run the following command to start the n8n server using Docker:
    ```bash
    docker-compose up -d
    ```

4.  **Access n8n**
    Open your browser and navigate to `http://localhost:5678`.
    - Default User: `admin`
    - Default Password: `password` (Change this immediately!)

5.  **Import Workflow**
    - Go to **Workflows** > **Import**.
    - Select the `Upwork-Automation-Final.json` file.
    - Save the workflow.

### Configuration

#### Credentials
You will need to set up the following credentials in n8n:
- **Apify Api**: Use your Apify API Token.
- **OpenAi Api**: Use your OpenAI API Key.
- **Airtable Api**: Use your Airtable API Key / token.

#### Workflow Variables
- Update specific nodes with your Airtable Base ID and Table Name if required.

## Testing
- Click **Execute Workflow** to run a manual test.
- Check the Execution Viewer for any errors.
- Verify data in Airtable.

## Enhancements Included
- Slack/Email Alerts for High Priority jobs.
- Skill-based scoring customization.
- Comprehensive error handling.
