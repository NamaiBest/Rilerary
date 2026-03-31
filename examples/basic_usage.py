"""
Example: Basic usage of Rilerary
"""

from rilerary import load_persona, get_available_personas, PersonaLoader, get_persona_info
from rilerary.utils import build_system_prompt


def example_list_personas():
    """List all available personas"""
    print("=" * 60)
    print("Example 1: List All Personas")
    print("=" * 60)
    
    personas = get_available_personas()
    print(f"Found {len(personas)} personas:\n")
    
    for persona_name in personas:
        info = get_persona_info(persona_name)
        print(f"{info['emoji']} {info['name']}")
        print(f"   {info['description']}")
        print()


def example_load_persona():
    """Load and inspect a specific persona"""
    print("=" * 60)
    print("Example 2: Load Chef Rile Persona")
    print("=" * 60)
    
    chef = load_persona("chef_rile")
    
    print(f"Name: {chef['persona_name']}")
    print(f"Emoji: {chef['emoji']}")
    print(f"Description: {chef['description']}")
    print(f"Tone: {chef['tone']}")
    print(f"Greeting: {chef['greeting']}")
    print(f"\nSpecialties:")
    for specialty in chef['specialties']:
        print(f"  - {specialty}")
    
    print(f"\nPrompt Template:")
    print(f"  {chef['prompt_template'][:100]}...")


def example_build_system_prompt():
    """Build a complete system prompt"""
    print("=" * 60)
    print("Example 3: Build System Prompt")
    print("=" * 60)
    
    persona = load_persona("motivation_rile")
    
    prompt = build_system_prompt(
        persona,
        additional_context="The user needs help with morning routines and productivity."
    )
    
    print("Generated system prompt:")
    print("-" * 60)
    print(prompt[:300] + "...")
    print("-" * 60)


def example_persona_loader_class():
    """Use PersonaLoader class"""
    print("=" * 60)
    print("Example 4: Using PersonaLoader Class")
    print("=" * 60)
    
    loader = PersonaLoader()
    
    # Get all personas
    all_personas = loader.get_all()
    print(f"Loaded {len(all_personas)} personas using PersonaLoader\n")
    
    # Get info about each
    for name, data in all_personas.items():
        print(f"{data.get('emoji', '🤖')} {data.get('persona_name', name)}")


def example_using_with_openai():
    """Example of how to use with OpenAI API (conceptual)"""
    print("=" * 60)
    print("Example 5: Integration Example (Conceptual)")
    print("=" * 60)
    
    persona = load_persona("tech_rile")
    
    print("How you might use this with OpenAI API:")
    print("-" * 60)
    print("""
# Import your AI library
from openai import OpenAI

# Load persona
from rilerary import load_persona

persona = load_persona("tech_rile")
client = OpenAI()

# Use persona's prompt template as system message
response = client.chat.completions.create(
    model="gpt-4",
    messages=[
        {"role": "system", "content": persona["prompt_template"]},
        {"role": "user", "content": "How do I optimize Python code?"}
    ]
)

print(response.choices[0].message.content)
    """)
    print("-" * 60)


if __name__ == "__main__":
    example_list_personas()
    print("\n\n")
    
    example_load_persona()
    print("\n\n")
    
    example_build_system_prompt()
    print("\n\n")
    
    example_persona_loader_class()
    print("\n\n")
    
    example_using_with_openai()
    
    print("\n" + "=" * 60)
    print("✅ All examples completed!")
    print("=" * 60)
