# Prompt for AI Agent: Upload Rilerary to PyPI

Copy and paste this entire prompt to an AI agent in the `/Users/namai/Documents/Project/rilerary` folder:

---

## Task: Publish the Rilerary Python Package to PyPI

I need help publishing my Python package called "rilerary" to PyPI (Python Package Index) so others can install it with `pip install rilerary`.

### Current Status

- **Package Location**: `/Users/namai/Documents/Project/rilerary`
- **Package Name**: rilerary
- **Version**: 0.1.0
- **Package Type**: Python library for managing Riley AI personas
- **Structure**: Complete with setup.py, README.md, LICENSE, and all source code
- **Testing**: Basic functionality tested and working locally

### What I Need You To Do

Guide me through the COMPLETE process of uploading this package to PyPI, including:

1. **Pre-Upload Checklist**
   - Verify all required files are in place (setup.py, README.md, LICENSE, etc.)
   - Check that the package structure is correct
   - Ensure version number is set properly
   - Verify that setup.py has all required metadata
   - Update any placeholder information (author name, email, URLs)

2. **Account Setup**
   - Guide me through creating a PyPI account (https://pypi.org/account/register/)
   - Explain how to set up two-factor authentication (recommended)
   - Help me create an API token for secure uploads
   - Show me how to configure the token in my environment

3. **Update Package Metadata**
   - Review setup.py and update any placeholder information
   - Set proper author name and email
   - Add correct GitHub repository URL
   - Verify classifiers and keywords
   - Ensure description is appropriate

4. **Build Tools Installation**
   - Install necessary build tools (build, twine)
   - Explain what each tool does
   - Show me the exact commands to run

5. **Package Building**
   - Clean any previous builds
   - Build the source distribution (sdist)
   - Build the wheel distribution (bdist_wheel)
   - Verify the build was successful
   - Show me what files were created in the dist/ folder

6. **Test Upload to TestPyPI (Optional but Recommended)**
   - Explain what TestPyPI is and why to use it
   - Show me how to upload to test.pypi.org first
   - Test installing from TestPyPI
   - Verify everything works before real upload

7. **Upload to PyPI**
   - Show me the exact twine upload command
   - Handle authentication (API token vs username/password)
   - Monitor the upload process
   - Verify the package appears on PyPI

8. **Post-Upload Verification**
   - Check the package page on PyPI
   - Test installation: `pip install rilerary`
   - Verify the README renders correctly on PyPI
   - Test importing the package after installation

9. **Future Updates**
   - Explain how to update the package version
   - Show the process for uploading new versions
   - Best practices for versioning (semantic versioning)

10. **Troubleshooting**
    - Common errors and how to fix them
    - What to do if the package name is already taken
    - How to handle authentication issues
    - What to do if uploads fail

### Important Context

- I'm on macOS
- I use zsh shell
- I have Python 3 installed
- The package has NO external dependencies (pure Python)
- The package includes JSON files that need to be included in the distribution
- I may have a virtual environment at `venv/` in the package directory

### Files You Should Review

Please check these files and suggest any necessary updates BEFORE we start the upload process:

1. **setup.py** - Main package configuration
2. **README.md** - Package documentation (will appear on PyPI)
3. **LICENSE** - MIT License
4. **MANIFEST.in** - Specifies which files to include
5. **rilerary/__init__.py** - Package version and exports

### What I DON'T Want

- Don't skip important steps
- Don't assume I know PyPI terminology
- Don't rush through authentication setup
- Don't skip the testing phase

### What I DO Want

- Step-by-step instructions with exact commands
- Explanations of what each command does
- Warnings about potential issues before I encounter them
- Best practices for package maintenance
- A final checklist to verify everything is working

### Success Criteria

At the end, I should be able to:
- See my package at https://pypi.org/project/rilerary/
- Install it with: `pip install rilerary`
- Import it with: `from rilerary import load_persona`
- Have it work exactly like it does in development mode
- Know how to update it in the future

### Special Requirements

- The package must include all JSON files from `rilerary/personas/`
- The README must render nicely on the PyPI page
- Need to handle the author name/email/URL updates
- Want to use API token authentication (most secure method)

### Let's Start

Please begin by:
1. Reviewing the current setup.py and other metadata files
2. Identifying what needs to be updated before upload
3. Then walking me through each step of the upload process

Show me EVERY command I need to run, and explain what it does. Let's make this package public!

---

## Additional Notes for the Agent

- I have already tested the package locally and it works
- All persona JSON files are in `rilerary/personas/`
- The package is currently installed in development mode with `pip install -e .`
- I want this to be a proper, professional release
- I may want to publish updates in the future, so teach me the workflow

Start by examining the files and telling me what needs to be updated!
