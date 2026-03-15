import os
from config import MAX_CHAR
from google import genai
from google.genai import types

def get_file_content(working_directory, file_path):
    abs_working_dir = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(abs_working_dir, file_path))

    if os.path.commonpath([abs_working_dir, target_dir]) != abs_working_dir:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_dir):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(target_dir, "r") as f:
            file_content_string = f.read(MAX_CHAR)
            if f.read(1):
                file_content_string += f'[...File "{file_path}" truncated at {MAX_CHAR} characters]'
            return file_content_string
    except Exception as e:
        return f'Error: File failure - {e}'

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Fetching python files within the specified directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="this is the target file or file directory")
        },
        required=['file_path']
    ),
)