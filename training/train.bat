@echo off
echo Iniciando o treinamento do NER hibrido com spaCy...
..\.venv\Scripts\python.exe -m spacy train base_config.cfg --paths.train ./train.spacy --paths.dev ./dev.spacy --output ../models/ner
echo Treinamento concluido! Os modelos estao na pasta models/ner/
pause
