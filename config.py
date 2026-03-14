from dataclasses import dataclass


@dataclass
class Config:
    token: str
    top_n: int = 10
    months: int = 12

    @property
    def headers(self) -> dict:
        return {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json",
        }
