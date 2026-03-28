import os
import re
import gzip

def merge_styles(content):
    # Encontra o conteúdo de todos os blocos <style>
    style_blocks = re.findall(r'<style.*?>(.*?)</style>', content, flags=re.DOTALL | re.IGNORECASE)

    if len(style_blocks) > 1:
        combined_css = "\n".join(style_blocks)
        # Unifica em um único bloco com o ID padrão do Plasma
        new_style_tag = f'<style id="current-color-scheme" type="text/css">{combined_css}</style>'

        # Remove todos os blocos antigos
        clean_content = re.sub(r'<style.*?>.*?</style>', "", content, flags=re.DOTALL | re.IGNORECASE)

        # Tenta inserir após <defs> ou logo após a abertura da tag <svg>
        if "</defs>" in clean_content:
            return clean_content.replace("</defs>", f"{new_style_tag}\n</defs>")
        else:
            return re.sub(r'(<svg.*?>)', r'\1' + new_style_tag, clean_content, count=1, flags=re.IGNORECASE)

    return None

def process_file(file_path):
    is_svgz = file_path.endswith(".svgz")
    try:
        if is_svgz:
            with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                content = f.read()
        else:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

        new_content = merge_styles(content)

        if new_content:
            if is_svgz:
                # Nível 9 de compressão para manter o padrão do autor
                with gzip.open(file_path, 'wt', encoding='utf-8', compresslevel=9) as f:
                    f.write(new_content)
            else:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
            return True
    except Exception as e:
        print(f"Erro em {file_path}: {e}")
    return False

print("Iniciando varredura no repositório Colloid-kde...")
count = 0
# Ignora pastas de controle de versão e build
ignore_dirs = {'.git', '.github'}

for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ignore_dirs]
    for file in files:
        if file.endswith((".svg", ".svgz")):
            if process_file(os.path.join(root, file)):
                count += 1
                print(f"Fix aplicado: {os.path.join(root, file)}")

print(f"\nConcluído! {count} arquivos foram corrigidos e recompactados.")
