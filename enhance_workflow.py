import json
import uuid

def create_node(name, node_type, position, parameters=None):
    return {
        "parameters": parameters or {},
        "name": name,
        "type": node_type,
        "typeVersion": 1,
        "position": position,
        "id": str(uuid.uuid4())
    }

def load_workflow(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def run():
    # Load the ORIGINAL Apify-based file
    workflow = load_workflow('Upwork Automation.json')
    nodes = workflow['nodes']
    connections = workflow['connections']

    # Helper to find node by name
    def get_node(name):
        return next((n for n in nodes if n['name'] == name), None)

    # 1. Parameterize Airtable (Create a record)
    airtable_node = get_node('Create a record')
    if airtable_node:
        airtable_node['parameters']['base'] = {
            "value": "={{ $env.AIRTABLE_BASE_ID }}",
            "mode": "id"
        }
        airtable_node['parameters']['table'] = {
            "value": "Upwork Leads", 
            "mode": "name" 
        }

    # 2. Add Error Handler (Mandatory Enhancement)
    # Find a good position relative to Airtable or last node
    ref_pos = airtable_node['position'] if airtable_node else [1000, 0]
    
    error_trigger_id = str(uuid.uuid4())
    error_trigger_node = {
        "parameters": {},
        "name": "Error Trigger",
        "type": "n8n-nodes-base.errorTrigger",
        "typeVersion": 1,
        "position": [ref_pos[0] + 200, ref_pos[1] + 400], 
        "id": error_trigger_id
    }
    nodes.append(error_trigger_node)

    error_email_id = str(uuid.uuid4())
    error_email_node = {
        "parameters": {
            "fromEmail": "admin@example.com",
            "toEmail": "user@example.com",
            "subject": "Workflow Error: {{ $json.execution.id }}",
            "text": "The workflow failed.\n\nError Message: {{ $json.execution.error.message }}\nStack Trace: {{ $json.execution.error.stack }}",
        },
        "name": "Send Error Email",
        "type": "n8n-nodes-base.emailSend",
        "typeVersion": 1,
        "position": [ref_pos[0] + 400, ref_pos[1] + 400],
        "id": error_email_id,
        "credentials": {
            "smtp": {
                "id": "",
                "name": "SMTP account"
            }
        }
    }
    nodes.append(error_email_node)

    connections['Error Trigger'] = {
        "main": [
            [{"node": "Send Error Email", "type": "main", "index": 0}]
        ]
    }

    # 3. Swap OpenAI for Hugging Face (Zephyr)
    openai_node = get_node('OpenAI Chat Model')
    if openai_node:
        hf_node_id = str(uuid.uuid4())
        hf_node = {
            "parameters": {
                "model": "HuggingFaceH4/zephyr-7b-beta",
                "options": {
                    "temperature": 0.1,
                    "maxTokens": 2048
                }
            },
            "name": "Hugging Face Chat Model",
            "type": "@n8n/n8n-nodes-langchain.lmChatHuggingFaceInference",
            "typeVersion": 1,
            "position": openai_node['position'],
            "id": hf_node_id,
            "retryOnFail": True,
            "maxTries": 3,
            "waitBetweenTries": 50000,
            "credentials": {
                "huggingFaceApi": {
                    "id": "",
                    "name": "Hugging Face account"
                }
            }
        }
        
        nodes.remove(openai_node)
        nodes.append(hf_node)
        
        if 'OpenAI Chat Model' in connections:
            del connections['OpenAI Chat Model']
            
        connections['Hugging Face Chat Model'] = {
            "ai_languageModel": [
                [
                    {
                        "node": "Analyse Job",
                        "type": "ai_languageModel",
                        "index": 0
                    }
                ]
            ]
        }
    
    # 4. Add "Is High Priority?" Logic (Was missing in original JSON?)
    # The original JSON goes: HTTP -> Edit Fields -> Analyse Job -> Create Record -> END
    # We need to add: Create Record -> Is High Priority? -> Send Email (Mock)
    
    # Check if 'Is High Priority?' exists (it likely doesn't in original)
    if not get_node('Is High Priority?'):
        # Create It
        priority_node_id = str(uuid.uuid4())
        priority_node = {
            "parameters": {
                "conditions": {
                    "string": [
                        {
                            "value1": "={{ $json.Priority }}",
                            "value2": "High"
                        }
                    ]
                }
            },
            "name": "Is High Priority?",
            "type": "n8n-nodes-base.if",
            "typeVersion": 1,
            "position": [ref_pos[0] + 200, ref_pos[1]],
            "id": priority_node_id
        }
        nodes.append(priority_node)
        
        # Connect Airtable -> Priority
        if 'Create a record' in connections:
             # It might be empty or have other stuff. Overwrite main output.
             connections['Create a record']['main'] = [
                 [{"node": "Is High Priority?", "type": "main", "index": 0}]
             ]
        
        # Create Email Node (Real SMTP)
        email_node_id = str(uuid.uuid4())
        email_node = {
            "parameters": {
                "fromEmail": "admin@example.com",
                "toEmail": "user@example.com",
                "subject": "=High Priority Job: {{ $json.Title }}",
                "text": "=A new high priority job has been found!\n\nTitle: {{ $json.Title }}\nScore: {{ $json.Score }}\nReason: {{ $json.Reason }}\nURL: {{ $json.URL }}"
            },
            "name": "Send Email",
            "type": "n8n-nodes-base.emailSend",
            "typeVersion": 1,
            "position": [ref_pos[0] + 400, ref_pos[1]],
            "id": email_node_id,
            "credentials": {
                "smtp": {
                    "id": "",
                    "name": "SMTP account"
                }
            }
        }
        nodes.append(email_node)
        
        # Connect Priority (True) -> Email
        connections['Is High Priority?'] = {
            "main": [
                [{"node": "Send Email", "type": "main", "index": 0}],
                [] # False path
            ]
        }

    # 5. Add Rate Limiter (SplitInBatches + Wait) BEFORE Analyse Job
    # Current (Original): Edit Fields -> Analyse Job
    # New: Edit Fields -> Set Skills (Missing in original?) -> SplitInBatches -> Wait -> Analyse Job
    # Wait, Original JSON has "Edit Fields" but NO "Set Skills". 
    # The "Analyse Job" prompt likely hardcodes skills or uses a variable?
    # Original prompt: "Score based on relevance to these skills: {{ $json.TargetSkills }}."
    # BUT "TargetSkills" is NOT defined in "Edit Fields". 
    # So we MUST add "Set Skills" node too, or else AI fails. 
    
    edit_fields_node = get_node('Edit Fields')
    analyse_job_node = get_node('Analyse Job')
    
    if edit_fields_node and analyse_job_node:
        # Create Set Skills Node
        skills_id = str(uuid.uuid4())
        skills_node = {
            "parameters": {
                "assignments": {
                    "assignments": [
                        {
                            "name": "TargetSkills",
                            "value": "n8n, AI, Automation, Voice Agents, Twilio",
                            "type": "string"
                        }
                    ]
                },
                "options": {}
            },
            "name": "Set Skills",
            "type": "n8n-nodes-base.set",
            "typeVersion": 3.4,
            "position": [edit_fields_node['position'][0] + 200, edit_fields_node['position'][1]],
            "id": skills_id
        }
        nodes.append(skills_node)
        
        # Create SplitInBatches
        split_id = str(uuid.uuid4())
        split_node = {
            "parameters": {
                "batchSize": 1,
                "options": {}
            },
            "name": "SplitInBatches",
            "type": "n8n-nodes-base.splitInBatches",
            "typeVersion": 1,
            "position": [skills_node['position'][0] + 200, skills_node['position'][1]],
            "id": split_id
        }
        nodes.append(split_node)
        
        # Create Wait
        wait_id = str(uuid.uuid4())
        wait_node = {
            "parameters": {
                "amount": 2,
                "unit": "seconds"
            },
            "name": "Wait",
            "type": "n8n-nodes-base.wait",
            "typeVersion": 1,
            "position": [split_node['position'][0] + 200, split_node['position'][1]],
            "id": wait_id
        }
        nodes.append(wait_node)
        
        # Shift Analyse Job & others right
        # ... (Skipping precise coord shifting for brevity, mostly visual)
        
        # Update Connections
        # Edit Fields -> Set Skills
        connections['Edit Fields'] = {
            "main": [[{"node": "Set Skills", "type": "main", "index": 0}]]
        }
        
        # Set Skills -> SplitInBatches
        connections['Set Skills'] = {
            "main": [[{"node": "SplitInBatches", "type": "main", "index": 0}]]
        }
        
        # SplitInBatches -> Wait
        connections['SplitInBatches'] = {
            "main": [[{"node": "Wait", "type": "main", "index": 0}]]
        }
        
        # Wait -> Analyse Job
        connections['Wait'] = {
            "main": [[{"node": "Analyse Job", "type": "main", "index": 0}]]
        }
        
        # Loop Back: Send Email -> SplitInBatches AND Is Priority (False) -> SplitInBatches
        if 'Send Email' in connections:
             connections['Send Email']['main'] = [[{"node": "SplitInBatches", "type": "main", "index": 0}]]
             
        if 'Is High Priority?' in connections:
             # Append to false path (index 1)
             connections['Is High Priority?']['main'][1].append({"node": "SplitInBatches", "type": "main", "index": 0})

    workflow['name'] = "Upwork Automation - Final (Apify + HF + RateLimited)"
    
    with open('Upwork-Automation-Final.json', 'w') as f:
        json.dump(workflow, f, indent=2)

if __name__ == '__main__':
    run()
