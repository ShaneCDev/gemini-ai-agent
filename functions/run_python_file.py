import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        absolute_path = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(absolute_path, file_path))
        valid_target_dir = os.path.commonpath([absolute_path, target_dir]) == absolute_path

        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'
    
        if not file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_dir]
        
        if args:
            command.extend(args)

        result = subprocess.run(command, cwd=absolute_path, capture_output=True, text=True, timeout=30)
        messages = []

        if result.returncode != 0:
            messages.append(f'Process exited with code {result.returncode}')

        if not result.stdout and not result.stderr:
            messages.append('No output produced')

        if result.stdout:
            messages.append(f'STDOUT:\n{result.stdout}')
        
        if result.stderr:
            messages.append(f'STDERR:\n{result.stderr}')
        
        return "\n".join(messages)
    except Exception as e:
        return f'Error: executing Python file: {e}'

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to execute"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional arguments that can be passed to the bot",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A single command line argument"
                )
            ),
        },
        required=["file_path"]
    ),
)