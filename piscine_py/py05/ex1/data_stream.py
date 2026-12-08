from abc import ABC, abstractmethod
import typing
from typing import Any


class DataProcessor(ABC):
    def __init__(self) -> None:
        self.pending: list[str] = []
        self.total_processed: int = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass

    @abstractmethod
    def ingest(self, data: Any) -> None:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass

    def output(self) -> tuple[int, str]:
        if len(self.pending) == 0:
            raise ValueError("No data to extract")
        rank = self.total_processed - len(self.pending)
        value = self.pending.pop(0)
        return (rank, value)


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, int | float):
            return True
        if isinstance(data, list):
            if len(data) == 0:
                return False
            for item in data:
                if not isinstance(item, int | float):
                    return False
            return True
        return False

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise TypeError("Improper numeric data")
        if not isinstance(data, list):
            items = [data]
        else:
            items = data
        for n in items:
            self.pending.append(str(n))
            self.total_processed += 1

    def get_name(self) -> str:
        return "Numeric Processor"


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, str):
            return True
        if isinstance(data, list):
            for item in data:
                if not isinstance(item, str):
                    return False
            return True
        return False

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise TypeError("Improper text data")
        if not isinstance(data, list):
            items = [data]
        else:
            items = data
        for s in items:
            self.pending.append(s)
            self.total_processed += 1

    def get_name(self) -> str:
        return "Text Processor"


class LogProcessor(DataProcessor):
    def _is_str_dict(self, d: Any) -> bool:
        if not isinstance(d, dict):
            return False
        for k, v in d.items():
            if not isinstance(k, str) or not isinstance(v, str):
                return False
        return True

    def validate(self, data: Any) -> bool:
        if self._is_str_dict(data):
            return True
        if isinstance(data, list):
            for item in data:
                if not self._is_str_dict(item):
                    return False
            return True
        return False

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if not self.validate(data):
            raise TypeError("Improper log data")
        if isinstance(data, list):
            items = data
        else:
            items = [data]
        for d in items:
            testo = ": ".join(d.values())
            self.pending.append(testo)
            self.total_processed += 1

    def get_name(self) -> str:
        return "Log Processor"


class DataStream():
    def __init__(self) -> None:
        self.processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        self.processors.append(proc)

    def process_stream(self, stream: list[typing.Any]) -> None:
        for element in stream:
            flag: bool = False
            for proc in self.processors:
                if proc.validate(element):
                    proc.ingest(element)
                    flag = True
                    break
            if not flag:
                print(
                    "DataStream error - Can't process "
                    f"element in stream: {element}"
                    )

    def print_processors_stats(self) -> None:
        print("== DataStream statistics ==")
        if len(self.processors) == 0:
            print("No processor found, no data")
            print()
        else:
            for proc in self.processors:
                print(
                    f"{proc.get_name()}: total {proc.total_processed} "
                    f"items processed, remaining {len(proc.pending)} "
                    "on processor"
                    )


def main() -> None:
    batch: list[typing.Any] = [
        "Hello World",
        [3.14, -1, 2.71],
        [{
           "log_level": "WARNING",
           "log_message": "Telnet access! Use ssh instead"
        },
         {
            "log_level": "INFO",
            "log_message": "User wil is connected"
         }],
        42,
        ["Hi", "five"],
    ]
    print("=== Code Nexus - Data Stream ===")
    print()
    print("Initialize Data Stream...")
    data = DataStream()
    data.print_processors_stats()
    numeric = NumericProcessor()
    text = TextProcessor()
    log = LogProcessor()
    print("Registering Numeric Data")
    print()
    data.register_processor(numeric)
    data.process_stream(batch)
    data.print_processors_stats()
    print()
    print("Registering other data processors")
    print("Send the same batch again")
    data.register_processor(text)
    data.register_processor(log)
    data.process_stream(batch)
    data.print_processors_stats()
    print()
    print(
        "Consume some elements from the data processors: "
        "Numeric 3, Text 2, Log 1")
    for _ in range(3):
        numeric.output()
    for _ in range(2):
        text.output()
    log.output()
    data.print_processors_stats()


if __name__ == "__main__":
    main()
