import os
import re


def convert_mdx_to_md(content: str) -> str:
    content = re.sub(r"^---.*?---", "", content, flags=re.DOTALL)
    content = re.sub(r"^(import|export).*?$", "", content, flags=re.MULTILINE)
    content = re.sub(r"<[^>]+>", "", content)
    return content.strip()


def main():
    source_dir = "docs"
    target_dir = "converted_md"

    for root, _, files in os.walk(source_dir):
        for file in files:
            if not file.endswith(".mdx"):
                continue
            src_path = os.path.join(root, file)

            rel_path = os.path.relpath(root, source_dir)
            dest_folder = os.path.join(target_dir, rel_path)
            os.makedirs(dest_folder, exist_ok=True)

            with open(src_path, "r", encoding="utf-8") as f:
                content = f.read()

            cleaned = convert_mdx_to_md(content)
            dest_file = os.path.join(dest_folder, file.replace(".mdx", ".md"))
            with open(dest_file, "w", encoding="utf-8") as f:
                f.write(cleaned)


if __name__ == "__main__":
    main()

