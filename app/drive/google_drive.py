import subprocess
import json
from pathlib import Path

class DriveClient:
    def __init__(self, cfg):
        self.folder_id = cfg["driveFolderId"]
        self.download_dir = Path(cfg["localDownloadDir"])
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = Path(__file__).resolve().parent.parent.parent / "state" / "drive_state.json"
        self.state = self._load_state()

    def _load_state(self):
        if self.state_file.exists():
            return json.loads(self.state_file.read_text("utf-8"))
        return {"processed": []}

    def _save_state(self):
        self.state_file.write_text(json.dumps(self.state, ensure_ascii=False, indent=2), "utf-8")

    def fetch_new_images(self):
        # gog drive search
        cmd = [
            "gog","drive","search",
            f"'{self.folder_id}' in parents and mimeType contains 'image/'",
            "--max","50","--json"
        ]
        out = subprocess.check_output(cmd)
        data = json.loads(out)
        files = data.get("files", [])
        new_files = [f for f in files if f["id"] not in self.state["processed"]]

        local_paths = []
        for f in new_files:
            file_id = f["id"]
            name = f["name"]
            local_path = self.download_dir / name
            subprocess.check_call(["gog","drive","download",file_id,"--out",str(local_path)])
            self.state["processed"].append(file_id)
            local_paths.append({"id": file_id, "name": name, "path": str(local_path)})

        self._save_state()
        return local_paths

    def delete_images(self, images):
        for img in images:
            subprocess.call(["gog","drive","delete",img["id"]])
