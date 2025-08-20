import json
import time
from pathlib import Path

class CheckpointManager:
    def __init__(self, checkpoint_file):
        """
        Inicializa o gerenciador de checkpoints.
        :param checkpoint_file: Caminho para o arquivo de checkpoint.
        """
        self.checkpoint_file = Path(checkpoint_file)
        # Se o arquivo de checkpoint não existir, cria um arquivo vazio
        if not self.checkpoint_file.exists():
            self.checkpoint_file.write_text("[]")  # Inicia com uma lista vazia

    def append_checkpoint(self, **kwargs):
        """
        Adiciona um novo checkpoint ao arquivo.
        :param filename: Nome do arquivo gerado no batch.
        """
        # Lê o conteúdo atual do arquivo de checkpoint
        with self.checkpoint_file.open("r") as f:
            checkpoints = json.load(f)

        filename = kwargs.get('filename', None)
        checkpoint_timestamp = kwargs.get('checkpoint_timestamp', None)

        print("Writing checkpoint")
        print(filename, checkpoint_timestamp)

        # Adiciona um novo registro com o nome do arquivo e o timestamp atual
        new_entry = {
            "filename": filename,
            "checkpoint_timestamp": checkpoint_timestamp  
        }
        checkpoints.append(new_entry)

        # Salva o arquivo atualizado
        with self.checkpoint_file.open("w") as f:
            json.dump(checkpoints, f, indent=4)

    def get_last_checkpoint(self):
        """
        Retorna o último checkpoint registrado.
        :return: Dicionário com o último checkpoint ou None se não houver registros.
        """
        with self.checkpoint_file.open("r") as f:
            checkpoints = json.load(f)

        if checkpoints:
            return checkpoints[-1]  # Retorna o último registro
        return None


# # Exemplo de uso
# if __name__ == "__main__":
#     # Inicializa o gerenciador de checkpoints
#     checkpoint_manager = CheckpointManager("checkpoints.json")

#     # Adiciona um novo checkpoint
#     checkpoint_manager.append_checkpoint("12343_my_file.json")

#     # Obtém o último checkpoint
#     last_checkpoint = checkpoint_manager.get_last_checkpoint()
#     print("Último checkpoint:", last_checkpoint)
