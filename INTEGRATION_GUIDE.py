"""
How to integrate Rilerary into your Chat Bot project
"""

# Step 1: Install rilerary in your chat bot's virtual environment
# -----------------------------------------------------------------
# cd "/Users/namai/Documents/Project/Chat bot"
# source .venv/bin/activate
# pip install -e ../rilerary


# Step 2: Update your app.py
# -----------------------------------------------------------------
# At the top of app.py, replace the load_persona function with this import:

from rilerary import load_persona, get_available_personas

# Remove or comment out your existing load_persona function:
# def load_persona(persona_name):
#     """Load a persona configuration from JSON file"""
#     try:
#         persona_file = os.path.join(PERSONAS_DIR, f"{persona_name}.json")
#         ...
#     except Exception as e:
#         ...


# Step 3: Everything else stays the same!
# -----------------------------------------------------------------
# Your existing code like this will work without any changes:

# sustainability_persona = load_persona("sustainability_rile")
# persona_data = load_persona(persona_name)
# locket_persona = load_persona("locket_visual_assistant")


# Step 4: (Optional) Enhanced features
# -----------------------------------------------------------------
# You can now use additional utilities:

from rilerary import PersonaLoader, get_persona_info
from rilerary.utils import build_system_prompt

# Get list of all personas for a dropdown/selection UI
available_personas = get_available_personas()
# Returns: ['chef_rile', 'teacher_rile', 'finance_rile', ...]

# Get quick info about a persona (lighter than loading full data)
info = get_persona_info("chef_rile")
# Returns: {'name': 'Chef Rile', 'description': '...', 'emoji': '👨‍🍳', ...}

# Build a complete system prompt with additional context
persona = load_persona("motivation_rile")
system_prompt = build_system_prompt(
    persona,
    additional_context="User is working on morning productivity"
)


# Example: Update your chat endpoint
# -----------------------------------------------------------------
@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Handle chat messages with Riley assistant"""
    
    # Load persona (now using rilerary!)
    persona_name = request.persona or "knowledge_rile"
    persona = load_persona(persona_name)
    
    # Build system prompt
    system_prompt = build_system_prompt(persona)
    
    # Rest of your code stays the same...
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": request.message}
    ]
    
    # ... continue with your AI call


# Benefits of using Rilerary
# -----------------------------------------------------------------
# ✅ Personas are now in a separate, reusable package
# ✅ Can use the same personas in other projects
# ✅ Easy to version control separately
# ✅ Can publish to PyPI for others to use
# ✅ Enhanced error handling and validation
# ✅ Additional utility functions
# ✅ Better organized code


# Migration Checklist
# -----------------------------------------------------------------
# [ ] Install rilerary in chat bot venv
# [ ] Add import statement
# [ ] Remove/comment old load_persona function
# [ ] Test all persona loading still works
# [ ] Test chat functionality
# [ ] Test locket mode
# [ ] Update any persona-related endpoints
# [ ] (Optional) Remove old personas/ folder from chat bot
#     (Keep it as backup for now)


# Rollback Plan (if needed)
# -----------------------------------------------------------------
# If something goes wrong, simply:
# 1. Remove the rilerary import
# 2. Uncomment your old load_persona function
# 3. pip uninstall rilerary
# Everything will work as before!
