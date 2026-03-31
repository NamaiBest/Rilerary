# Rilerary - Quick Start Guide 🚀

## ✅ What You Now Have

Your **rilerary** Python library is complete and working! Here's what was created:

```
rilerary/
├── rilerary/                    # Main package
│   ├── __init__.py             # Package initialization
│   ├── loader.py               # Persona loading logic
│   ├── utils.py                # Utility functions
│   └── personas/               # All 8 persona JSON files
│       ├── chef_rile.json
│       ├── teacher_rile.json
│       ├── finance_rile.json
│       ├── tech_rile.json
│       ├── motivation_rile.json
│       ├── sustainability_rile.json
│       ├── knowledge_rile.json
│       └── locket_visual_assistant.json
├── examples/
│   └── basic_usage.py          # Working examples
├── setup.py                     # Package configuration
├── README.md                    # Full documentation
├── LICENSE                      # MIT License
├── MANIFEST.in                  # Include JSON files
├── .gitignore                   # Git ignore file
└── requirements.txt             # Dependencies (none needed!)
```

## 🎯 How to Use It

### Option 1: Use Locally (Development Mode)

```bash
cd /Users/namai/Documents/Project/rilerary
python3 -m venv venv
source venv/bin/activate
pip install -e .

# Test it
python examples/basic_usage.py
```

### Option 2: Install in Your Chat Bot Project

```bash
# From your chat bot directory
cd "/Users/namai/Documents/Project/Chat bot"
source .venv/bin/activate
pip install -e ../rilerary
```

Then update your `app.py`:

```python
# OLD WAY
def load_persona(persona_name):
    persona_file = os.path.join(PERSONAS_DIR, f"{persona_name}.json")
    # ... etc

# NEW WAY - just import rilerary!
from rilerary import load_persona

# That's it! Use it exactly the same way
chef = load_persona("chef_rile")
```

### Option 3: Publish to PyPI (Make it installable for everyone)

1. **Create PyPI account**: https://pypi.org/account/register/

2. **Install build tools**:
```bash
pip install build twine
```

3. **Build the package**:
```bash
cd /Users/namai/Documents/Project/rilerary
python -m build
```

4. **Upload to PyPI**:
```bash
twine upload dist/*
```

5. **Anyone can install it**:
```bash
pip install rilerary
```

## 📦 What Was Ported from Your Chat Bot

✅ **All 8 persona JSON files** - Complete with:
- Core principles
- Response guidelines
- Specialties
- Prompt templates
- Rubrics

✅ **Persona loading logic** - Enhanced with:
- Error handling
- Multiple loading methods
- Custom directory support
- Validation

✅ **Utility functions** - For:
- Building system prompts
- Extracting specialties
- Formatting responses
- Validating personas

## 🔧 Next Steps

### 1. Update Your Chat Bot to Use Rilerary

Replace your current `load_persona` function:

**In your app.py:**
```python
# At the top, add:
from rilerary import load_persona

# Remove or comment out your old load_persona function
# def load_persona(persona_name):
#     ...

# Everything else stays the same!
```

### 2. Set Up Git Repository

```bash
cd /Users/namai/Documents/Project/rilerary
git init
git add .
git commit -m "Initial commit: Rilerary persona library"

# Create repo on GitHub, then:
git remote add origin https://github.com/YourUsername/rilerary.git
git push -u origin main
```

### 3. Add More Features (Optional)

Ideas for future enhancements:
- Add persona validation tools
- Create persona editor/creator
- Add persona versioning
- Create web interface for browsing personas
- Add persona categories/tags
- Support for multiple languages

## 📝 Using in Different Projects

### With OpenAI

```python
from openai import OpenAI
from rilerary import load_persona

client = OpenAI()
persona = load_persona("chef_rile")

response = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": persona["prompt_template"]},
        {"role": "user", "content": "How do I make pasta?"}
    ]
)
```

### With Anthropic Claude

```python
from anthropic import Anthropic
from rilerary import load_persona

client = Anthropic()
persona = load_persona("tech_rile")

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    system=persona["prompt_template"],
    messages=[
        {"role": "user", "content": "Explain Python decorators"}
    ]
)
```

### With Any AI Framework

```python
from rilerary import load_persona, build_system_prompt

persona = load_persona("motivation_rile")
system_prompt = build_system_prompt(
    persona,
    additional_context="Focus on morning routines"
)

# Use system_prompt with your AI framework
```

## 🎨 Creating Custom Personas

Create new JSON file in `rilerary/personas/`:

```json
{
  "persona_name": "Your New Persona",
  "description": "What this persona does",
  "tone": "How it communicates",
  "greeting": "Hello message",
  "emoji": "🎭",
  "specialties": [
    "Thing 1",
    "Thing 2"
  ],
  "prompt_template": "System instructions here",
  "response_style": "How to respond",
  "rubric": {
    "core_principles": {},
    "response_guidelines": {}
  }
}
```

## 🐛 Troubleshooting

**Import Error**: Make sure you've installed the package
```bash
pip install -e .
```

**Can't Find Personas**: Check that JSON files are in `rilerary/personas/`

**Module Not Found**: Activate your virtual environment
```bash
source venv/bin/activate  # On Mac/Linux
```

## 📚 Documentation

Full API documentation is in the README.md file. Key functions:

- `load_persona(name)` - Load a persona
- `get_available_personas()` - List all personas
- `get_persona_info(name)` - Get basic info
- `PersonaLoader()` - Advanced usage class
- `build_system_prompt()` - Create complete prompts

## 🎉 Success!

Your Riley persona system is now a **reusable Python library**! You can:

✅ Use it in multiple projects
✅ Share it with others
✅ Publish to PyPI
✅ Version control it separately
✅ Install it like any other package

---

**Need help?** The examples folder has working code you can reference!
