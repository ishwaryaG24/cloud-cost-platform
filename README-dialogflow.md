# Connecting Dialogflow CX — Step by Step

Your backend now has a working webhook at `/api/dialogflow/webhook`
(see `routers/dialogflow_webhook.py`). This guide walks through the
Google Cloud Console side: creating the agent, intents, and wiring the
webhook.

## 1. Expose Your Local Backend to the Internet

Dialogflow CX runs in Google's cloud — it cannot call `127.0.0.1` on
your laptop directly. For testing, use a tunnel:

```bash
# Option A: ngrok (easiest)
ngrok http 8000
```

This gives you a public URL like `https://abcd1234.ngrok-free.app`.
Your webhook URL becomes:
```
https://abcd1234.ngrok-free.app/api/dialogflow/webhook
```

(For production, you'd deploy the backend properly — e.g. Cloud Run —
instead of tunneling.)

## 2. Create the Dialogflow CX Agent

1. Go to **https://dialogflow.cloud.google.com/cx**
2. Select or create a GCP project
3. Click **Create Agent** → name it `CloudCostAssistant` → choose a
   region and default language (English) → **Save**

## 3. Create the Webhook

1. In the left sidebar, click **Manage → Webhooks**
2. Click **Create**
3. Name: `cost-platform-webhook`
4. Webhook URL: paste your ngrok URL + `/api/dialogflow/webhook`
5. Save

## 4. Create Intents

Go to **Build → Intents → Create**. Create these five, each with a
few training phrases:

| Intent Name | Example Training Phrases |
|---|---|
| `check.provider.cost` | "What's my AWS bill?", "How much did I spend on Azure?" |
| `check.total.cost` | "What's my total cloud spend?", "How much am I spending overall?" |
| `show.idle.resources` | "Show me idle resources", "What's being wasted?" |
| `check.budget.alerts` | "Any budget alerts?", "Am I over budget?" |
| `get.recommendations` | "How can I save money?", "Give me recommendations" |

## 5. Create the `cloud_provider` Entity (for provider-specific questions)

1. **Build → Entity Types → Create**
2. Name: `cloud_provider`
3. Add entries: `AWS` (synonyms: aws, amazon), `Azure` (synonyms: azure,
   microsoft), `GCP` (synonyms: gcp, google cloud, google)
4. In the `check.provider.cost` intent, annotate "AWS" in your training
   phrases with this entity so Dialogflow extracts it as a parameter.

## 6. Attach the Webhook to Each Page

For each intent's route (in the Default Start Flow):

1. Click the route matching the intent (e.g. `check.provider.cost`)
2. Under **Fulfillment**, enable **Webhook** → select
   `cost-platform-webhook`
3. Set the **tag** field to match exactly what the backend expects:
   - `check_provider_cost`
   - `check_total_cost`
   - `show_idle_resources`
   - `check_budget_alerts`
   - `get_recommendations`

   (These tags are what `dialogflow_webhook.py` reads from
   `fulfillmentInfo.tag` to decide which query to run.)

4. Leave the "Agent says" response empty — the webhook provides the
   response text.

## 7. Test It

Use the **Simulator** panel on the right side of the console. Type:
```
What's my AWS bill this month?
```

You should see the webhook get called and a response like:
```
Your AWS spend this month is $5,967.89.
```

If nothing comes back, check:
- Is ngrok still running? (Free ngrok URLs expire when you close it)
- Is your backend (`uvicorn main:app --reload`) still running?
- Check the **Diagnostic Info** panel in the simulator for the raw
  webhook request/response — this tells you exactly what was sent.

## 8. Embed in the React Frontend

Once the agent is published, add the Dialogflow Messenger widget to
`frontend/index.html`, just before `</body>`:

```html
<script src="https://www.gstatic.com/dialogflow-console/fast/messenger-cx/bootstrap.js?v=1"></script>
<df-messenger
  project-id="YOUR_GCP_PROJECT_ID"
  agent-id="YOUR_AGENT_ID"
  language-code="en"
  max-query-length="-1">
  <df-messenger-chat-bubble chat-title="Cost Assistant"></df-messenger-chat-bubble>
</df-messenger>
```

`agent-id` is in the Dialogflow CX console URL after you open your
agent, or under **Agent Settings**.

## Cost Note

Dialogflow CX charges per request (~$0.007/request for text). New GCP
accounts get $300 free credit for 90 days — more than enough to build
and demo this.
