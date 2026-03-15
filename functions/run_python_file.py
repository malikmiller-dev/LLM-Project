import os
import subprocess
from google import genai
from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    abs_working_dir = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(abs_working_dir, file_path))
    is_outside = os.path.commonpath([abs_working_dir, target_dir]) != abs_working_dir
    print(target_dir)
    try:
        if is_outside:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_dir.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_dir]

        if args:
            command.extend(args)

        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, timeout=30, cwd=abs_working_dir)

        if result.returncode != 0:
            return f'Process exited with code {result.returncode}'
        elif not result.stdout and not result.stderr:
            return "No output produced"
        else:
            return f'STDOUT:{result.stdout}\nSTDERR:{result.stderr}'


    except Exception as e:
        return f'Error: executing Python File: {e}'

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file within the working directory and returns its output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to run, relative to the working directory"),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of arguments to pass to the Python script")
        },
        required=['file_path']
    ),
)