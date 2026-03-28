import os
import re
import glob
from deep_translator import GoogleTranslator

translator = GoogleTranslator(source='auto', target='en')
src_dir = r'c:\Users\benki\Documents\Code\MiroFish\frontend\src'

def translate_chinese(text):
    # Find all segments that contain at least one Chinese character
    # We will match any contiguous block of characters that is NOT standard ASCII code/symbols
    # To be safe, just match contiguous blocks of Chinese characters
    # But wait, sometimes there are mixed punctuations like 【 or 】 or ，
    # Let's match any contiguous string of non-ASCII characters
    
    # regex to find contiguous non-ASCII characters
    pattern = re.compile(r'[^\x00-\x7F]+')
    
    def replacer(match):
        segment = match.group(0)
        try:
            translated = translator.translate(segment)
            if translated:
                return " " + translated + " "
            return segment
        except Exception as e:
            print(f"Translation failed for {segment}: {e}")
            return segment

    return pattern.sub(replacer, text)

vue_files = glob.glob(os.path.join(src_dir, '**', '*.vue'), recursive=True)
js_files = glob.glob(os.path.join(src_dir, '**', '*.js'), recursive=True)
ts_files = glob.glob(os.path.join(src_dir, '**', '*.ts'), recursive=True)

all_files = vue_files + js_files + ts_files

for file_path in all_files:
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        changed = False
        new_lines = []
        for line in lines:
            if re.search(r'[^\x00-\x7F]', line): # if contains non-ASCII
                new_line = translate_chinese(line)
                new_lines.append(new_line)
                changed = True
            else:
                new_lines.append(line)
                
        if changed:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)
            print(f"Translated file: {file_path}")
            
    except Exception as e:
        print(f"Error processing file {file_path}: {e}")

print("Repository translation check complete.")
