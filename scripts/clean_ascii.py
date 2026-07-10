import glob

def clean_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Keep only ASCII characters
    cleaned_content = ''.join([c for c in content if ord(c) < 128])
    
    if content != cleaned_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(cleaned_content)
        print(f"Cleaned non-ASCII characters from {filepath}")

for f in glob.glob('src/*.py') + glob.glob('scripts/*.py'):
    clean_file(f)
