from dotenv import load_dotenv
from pathlib import Path
import glob
import yaml
import re
import os
from pathlib import Path

load_dotenv()

KNOWLEDGE_FOLDER_DOMAIN = "ofbiz-knowledge\\domains"
KNOWLEDGE_FOLDER_TABLES = "ofbiz-knowledge\\tables"

docs = {}

def kn_load_domain(name :str = None)-> kndocuments:
    if name != None :
        filename = KNOWLEDGE_FOLDER_DOMAIN + "/*" + name+ "*.md"
    else:
        filename = KNOWLEDGE_FOLDER_DOMAIN + "/**/*.md"
                      
    for path in glob.glob(filename,recursive=True):
        filename = Path(path).stem()            
        file_text  = open(path,encoding="utf-8").read()
        # Split the text on the frontmatter dashes '---'
        pattern = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
        match = pattern.match(file_text)

        if match:
            yaml_block = match.group(1)
            content = file_text[match.end():].strip()
            
            # Fix the non-compliant YAML: Convert '* item' into '- item'
            # This replaces '*' only if it sits at the start of a line (with optional spaces)
            fixed_yaml_block = re.sub(r"^(\s*)\*(\s+)", r"\1-\2", yaml_block, flags=re.MULTILINE)
            content = re.sub(r"^(\s*)\*(\s+)", r"\1-\2", content, flags=re.MULTILINE)
            #print("content",content)
            # Also clean up inline lists if they were written as tags: [*ofbiz, *order]
            fixed_yaml_block = fixed_yaml_block.replace('[*', '[- ')

            # Parse the corrected YAML text safely
            try:
                metadata = yaml.safe_load(fixed_yaml_block) or {}
            except yaml.YAMLError as e:
                print(f"Failed to parse YAML even after fix: {e}")
                metadata = {"error": "Invalid YAML structure", "raw_block": yaml_block}
            key = os.path.basename(path).replace(".md","").replace("-","_")    
            docs[key]  = {"path" : path , "meta": metadata, "text" : content}
        else:
            metadata = {}
            content = file_text.strip()            
    return docs
        
def kn_load_tables(domains: list)-> kndocuments:
    for path in glob.glob(KNOWLEDGE_FOLDER_TABLES + "/**/*.md",recursive=True):
        file_text  = open(path,encoding="utf-8").read()
        # Split the text on the frontmatter dashes '---'
        pattern = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
        match = pattern.match(file_text)

        if match:
            yaml_block = match.group(1)
            content = file_text[match.end():].strip()
            
            # Fix the non-compliant YAML: Convert '* item' into '- item'
            # This replaces '*' only if it sits at the start of a line (with optional spaces)
            fixed_yaml_block = re.sub(r"^(\s*)\*(\s+)", r"\1-\2", yaml_block, flags=re.MULTILINE)
            content = re.sub(r"^(\s*)\*(\s+)", r"\1-\2", content, flags=re.MULTILINE)
            #print("content",content)
            # Also clean up inline lists if they were written as tags: [*ofbiz, *order]
            fixed_yaml_block = fixed_yaml_block.replace('[*', '[- ')

            # Parse the corrected YAML text safely
            try:
                metadata = yaml.safe_load(fixed_yaml_block) or {}
            except yaml.YAMLError as e:
                print(f"Failed to parse YAML even after fix: {e}")
                metadata = {"error": "Invalid YAML structure", "raw_block": yaml_block}
            key = os.path.basename(path).replace(".md","").replace("-","_")    
            docs[key]  = {"path" : path , "meta": metadata, "text" : content}
        else:
            metadata = {}
            content = file_text.strip()            
    return docs
  

if __name__ == "__main__":
    kndomaindocs = kn_load_tables()
    print(kndomaindocs)