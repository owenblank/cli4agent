#!/usr/bin/env python3
"""
Verify all command examples in README.md use correct parameter order
"""

import re
from pathlib import Path

def check_command_format(command):
    """Check if command uses correct parameter order"""
    # Remove leading/trailing whitespace and continuation markers
    command = command.strip().strip('\\').strip()

    # Skip empty commands or comments
    if not command or command.startswith('#'):
        return True, "Comment or empty"

    # Skip variable assignments and exports
    if '=' in command and 'cli' not in command.lower():
        return True, "Variable assignment"

    # Pattern for correct format: global-params... subcommand sub-params...
    # This is a simplified check - real argparse is more complex

    # Check if --auth-token or --output appear after subcommand
    subcommands = ['create-chat-completion', 'get-user', 'get-users', 'get-data',
                  'get-customers', 'subcommand']

    has_subcommand = any(sub in command for sub in subcommands)

    if not has_subcommand:
        return True, "No subcommand found (might be a different command type)"

    # Find position of subcommand
    subcommand_pos = len(command)
    for sub in subcommands:
        pos = command.find(sub)
        if pos != -1:
            subcommand_pos = min(subcommand_pos, pos)

    # Check if global params appear after subcommand
    global_params = ['--auth-token', '--api-key', '--output', '-o']
    issues = []

    for param in global_params:
        # Find all occurrences of this parameter
        pos = 0
        while True:
            pos = command.find(param, pos)
            if pos == -1:
                break

            # Check if this parameter appears after subcommand
            if pos > subcommand_pos:
                issues.append(f"{param} at position {pos} appears after subcommand (position {subcommand_pos})")
            pos += len(param)

    if issues:
        return False, f"Parameter order issue: {'; '.join(issues)}"

    return True, "Correct format"

def main():
    """Main verification function"""
    readme_path = Path("README.md")
    if not readme_path.exists():
        print(f"README.md not found at {readme_path}")
        return 1

    content = readme_path.read_text(encoding='utf-8')

    # Find all code blocks with bash commands
    code_blocks = re.findall(r'```bash\n(.*?)\n```', content, re.DOTALL)

    total_commands = 0
    correct_commands = 0
    issues = []

    print("Checking command examples in README.md...")
    print("=" * 60)

    for i, block in enumerate(code_blocks, 1):
        lines = block.split('\n')
        for line_num, line in enumerate(lines, 1):
            # Skip comments and empty lines
            if not line.strip() or line.strip().startswith('#'):
                continue

            # Skip multi-line commands
            if line.strip().endswith('\\'):
                continue

            total_commands += 1
            is_correct, message = check_command_format(line)

            if is_correct:
                correct_commands += 1
            else:
                issues.append(f"Block {i}, Line {line_num}: {line.strip()}")
                issues.append(f"  Issue: {message}")

    print(f"\nTotal commands checked: {total_commands}")
    print(f"Correct format: {correct_commands}")
    print(f"Issues found: {len(issues)}")

    if issues:
        print(f"\n{'='*60}")
        print("Issues found:")
        for issue in issues[:10]:  # Show first 10 issues
            print(issue)
        if len(issues) > 10:
            print(f"... and {len(issues) - 10} more issues")
        return 1
    else:
        print(f"\n{'='*60}")
        print("SUCCESS: All command examples use correct parameter order!")
        return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())
