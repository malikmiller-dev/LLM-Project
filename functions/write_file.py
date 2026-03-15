import os
from google import genai
from google.genai import types



def write_file(working_directory, file_path, content):
    abs_working_dir = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(abs_working_dir, file_path))
    is_outside = os.path.commonpath([abs_working_dir, target_dir]) != abs_working_dir
    try:
        if is_outside:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_dir):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(target_dir), exist_ok=True)

        with open(target_dir, "w") as f:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: {e}'


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="writing to specified files within the directory with content",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory "
                            "(default is the working directory itself)"),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory "
                            "(default is the working directory itself)"),
        },
        required=['file_path', 'content'],
    ),
)