from abc import ABC, abstractmethod


# =========================================================
# 1-БӨЛІМ. DECORATOR PATTERN - ОТЧЕТ ЖҮЙЕСІ
# =========================================================

class IReport(ABC):
    @abstractmethod
    def generate(self):
        pass


class SalesReport(IReport):
    def generate(self):
        data = [
            {"date": "2026-03-10", "amount": 1200, "product": "Laptop"},
            {"date": "2026-03-12", "amount": 800, "product": "Mouse"},
            {"date": "2026-03-15", "amount": 1500, "product": "Phone"},
            {"date": "2026-03-18", "amount": 400, "product": "Keyboard"},
        ]
        return data


class UserReport(IReport):
    def generate(self):
        data = [
            {"date": "2026-03-10", "name": "Ali", "age": 20, "status": "VIP"},
            {"date": "2026-03-12", "name": "Aruzhan", "age": 19, "status": "New"},
            {"date": "2026-03-15", "name": "Diana", "age": 22, "status": "VIP"},
            {"date": "2026-03-18", "name": "Nurlan", "age": 25, "status": "Regular"},
        ]
        return data


class ReportDecorator(IReport):
    def __init__(self, report):
        self._report = report

    def generate(self):
        return self._report.generate()


class DateFilterDecorator(ReportDecorator):
    def __init__(self, report, start_date, end_date):
        super().__init__(report)
        self.start_date = start_date
        self.end_date = end_date

    def generate(self):
        data = self._report.generate()
        if isinstance(data, list):
            filtered = [
                item for item in data
                if self.start_date <= item.get("date", "") <= self.end_date
            ]
            return filtered
        return data


class SortingDecorator(ReportDecorator):
    def __init__(self, report, sort_key):
        super().__init__(report)
        self.sort_key = sort_key

    def generate(self):
        data = self._report.generate()
        if isinstance(data, list):
            try:
                return sorted(data, key=lambda x: x.get(self.sort_key))
            except Exception as e:
                print(f"[SortingDecorator] Сорттау қатесі: {e}")
                return data
        return data


class AmountFilterDecorator(ReportDecorator):
    def __init__(self, report, min_amount):
        super().__init__(report)
        self.min_amount = min_amount

    def generate(self):
        data = self._report.generate()
        if isinstance(data, list):
            filtered = [
                item for item in data
                if item.get("amount", 0) >= self.min_amount
            ]
            return filtered
        return data


class UserStatusFilterDecorator(ReportDecorator):
    def __init__(self, report, required_status):
        super().__init__(report)
        self.required_status = required_status

    def generate(self):
        data = self._report.generate()
        if isinstance(data, list):
            filtered = [
                item for item in data
                if item.get("status", "") == self.required_status
            ]
            return filtered
        return data


class CsvExportDecorator(ReportDecorator):
    def generate(self):
        data = self._report.generate()

        if not isinstance(data, list) or len(data) == 0:
            return "CSV EXPORT:\nNo data"

        headers = data[0].keys()
        csv_lines = [",".join(headers)]

        for row in data:
            csv_lines.append(",".join(str(row.get(h, "")) for h in headers))

        return "CSV EXPORT:\n" + "\n".join(csv_lines)


class PdfExportDecorator(ReportDecorator):
    def generate(self):
        data = self._report.generate()

        result = "PDF EXPORT:\n"
        result += "=====================\n"

        if isinstance(data, list):
            for item in data:
                result += str(item) + "\n"
        else:
            result += str(data) + "\n"

        result += "====================="
        return result


def create_report_dynamically(report_type, options):
    """
    Пайдаланушы сұранысына қарай динамикалық түрде отчет пен декораторларды таңдайды.
    options мысалы:
    {
        "date_filter": ("2026-03-10", "2026-03-15"),
        "sort_by": "amount",
        "min_amount": 1000,
        "user_status": "VIP",
        "export": "csv"
    }
    """
    if report_type == "sales":
        report = SalesReport()
    elif report_type == "users":
        report = UserReport()
    else:
        raise ValueError("Белгісіз есеп түрі!")

    if "date_filter" in options:
        start_date, end_date = options["date_filter"]
        report = DateFilterDecorator(report, start_date, end_date)

    if "sort_by" in options:
        report = SortingDecorator(report, options["sort_by"])

    if "min_amount" in options:
        report = AmountFilterDecorator(report, options["min_amount"])

    if "user_status" in options:
        report = UserStatusFilterDecorator(report, options["user_status"])

    if "export" in options:
        if options["export"] == "csv":
            report = CsvExportDecorator(report)
        elif options["export"] == "pdf":
            report = PdfExportDecorator(report)

    return report


# =========================================================
# 2-БӨЛІМ. ADAPTER PATTERN - ЛОГИСТИКА ЖҮЙЕСІ
# =========================================================

class IInternalDeliveryService(ABC):
    @abstractmethod
    def DeliverOrder(self, order_id):
        pass

    @abstractmethod
    def GetDeliveryStatus(self, order_id):
        pass

    @abstractmethod
    def CalculateDeliveryCost(self, order_id, weight):
        pass


class InternalDeliveryService(IInternalDeliveryService):
    def DeliverOrder(self, order_id):
        print(f"[InternalDelivery] Тапсырыс {order_id} ішкі қызмет арқылы жеткізілуге жіберілді.")

    def GetDeliveryStatus(self, order_id):
        return f"[InternalDelivery] Тапсырыс {order_id} статусы: Жолда"

    def CalculateDeliveryCost(self, order_id, weight):
        return 500 + weight * 100


# -------------------------
# Сыртқы логистика A
# -------------------------
class ExternalLogisticsServiceA:
    def ShipItem(self, item_id):
        print(f"[External A] Зат {item_id} жіберілді.")

    def TrackShipment(self, shipment_id):
        return f"[External A] Жеткізу статусы: Қоймадан шықты"

    def GetPrice(self, item_id, weight):
        return 700 + weight * 120


class LogisticsAdapterA(IInternalDeliveryService):
    def __init__(self, external_service):
        self.external_service = external_service

    def DeliverOrder(self, order_id):
        try:
            print("[AdapterA] Лог: DeliverOrder шақырылды")
            item_id = int(order_id)
            self.external_service.ShipItem(item_id)
        except Exception as e:
            print(f"[AdapterA] Қате: {e}")

    def GetDeliveryStatus(self, order_id):
        try:
            print("[AdapterA] Лог: GetDeliveryStatus шақырылды")
            shipment_id = int(order_id)
            return self.external_service.TrackShipment(shipment_id)
        except Exception as e:
            return f"[AdapterA] Қате: {e}"

    def CalculateDeliveryCost(self, order_id, weight):
        try:
            print("[AdapterA] Лог: CalculateDeliveryCost шақырылды")
            item_id = int(order_id)
            return self.external_service.GetPrice(item_id, weight)
        except Exception as e:
            print(f"[AdapterA] Қате: {e}")
            return 0


# -------------------------
# Сыртқы логистика B
# -------------------------
class ExternalLogisticsServiceB:
    def SendPackage(self, package_info):
        print(f"[External B] Пакет жіберілді: {package_info}")

    def CheckPackageStatus(self, tracking_code):
        return f"[External B] Пакет статусы: Тасымалдауда"

    def EstimateCost(self, package_info, weight):
        return 1000 + weight * 150


class LogisticsAdapterB(IInternalDeliveryService):
    def __init__(self, external_service):
        self.external_service = external_service

    def DeliverOrder(self, order_id):
        try:
            print("[AdapterB] Лог: DeliverOrder шақырылды")
            package_info = f"OrderPackage-{order_id}"
            self.external_service.SendPackage(package_info)
        except Exception as e:
            print(f"[AdapterB] Қате: {e}")

    def GetDeliveryStatus(self, order_id):
        try:
            print("[AdapterB] Лог: GetDeliveryStatus шақырылды")
            tracking_code = f"TR-{order_id}"
            return self.external_service.CheckPackageStatus(tracking_code)
        except Exception as e:
            return f"[AdapterB] Қате: {e}"

    def CalculateDeliveryCost(self, order_id, weight):
        try:
            print("[AdapterB] Лог: CalculateDeliveryCost шақырылды")
            package_info = f"OrderPackage-{order_id}"
            return self.external_service.EstimateCost(package_info, weight)
        except Exception as e:
            print(f"[AdapterB] Қате: {e}")
            return 0


# -------------------------
# Қосымша сыртқы логистика C
# -------------------------
class ExternalLogisticsServiceC:
    def CreateDelivery(self, code, mass):
        print(f"[External C] Delivery құрылды: code={code}, mass={mass}")

    def ReadStatus(self, code):
        return f"[External C] Статус: Курьерге берілді"

    def DeliveryFee(self, mass):
        return 900 + mass * 200


class LogisticsAdapterC(IInternalDeliveryService):
    def __init__(self, external_service):
        self.external_service = external_service

    def DeliverOrder(self, order_id):
        try:
            print("[AdapterC] Лог: DeliverOrder шақырылды")
            self.external_service.CreateDelivery(order_id, 1)
        except Exception as e:
            print(f"[AdapterC] Қате: {e}")

    def GetDeliveryStatus(self, order_id):
        try:
            print("[AdapterC] Лог: GetDeliveryStatus шақырылды")
            return self.external_service.ReadStatus(order_id)
        except Exception as e:
            return f"[AdapterC] Қате: {e}"

    def CalculateDeliveryCost(self, order_id, weight):
        try:
            print("[AdapterC] Лог: CalculateDeliveryCost шақырылды")
            return self.external_service.DeliveryFee(weight)
        except Exception as e:
            print(f"[AdapterC] Қате: {e}")
            return 0


# -------------------------
# Фабрика
# -------------------------
class DeliveryServiceFactory:
    @staticmethod
    def get_service(service_type):
        if service_type == "internal":
            return InternalDeliveryService()
        elif service_type == "external_a":
            return LogisticsAdapterA(ExternalLogisticsServiceA())
        elif service_type == "external_b":
            return LogisticsAdapterB(ExternalLogisticsServiceB())
        elif service_type == "external_c":
            return LogisticsAdapterC(ExternalLogisticsServiceC())
        else:
            raise ValueError("Белгісіз жеткізу қызметі!")


# =========================================================
# 3-БӨЛІМ. КЛИЕНТТІК КОД / ТЕСТ
# =========================================================

def test_decorator_pattern():
    print("\n" + "=" * 60)
    print("DECORATOR PATTERN ТЕСТІ")
    print("=" * 60)

    # 1-мысал: Sales report + date filter + sorting + csv export
    options1 = {
        "date_filter": ("2026-03-10", "2026-03-15"),
        "sort_by": "amount",
        "export": "csv"
    }
    report1 = create_report_dynamically("sales", options1)
    print("\n[1] Sales Report -> Date Filter -> Sorting -> CSV")
    print(report1.generate())

    # 2-мысал: Sales report + amount filter + pdf export
    options2 = {
        "min_amount": 1000,
        "export": "pdf"
    }
    report2 = create_report_dynamically("sales", options2)
    print("\n[2] Sales Report -> Amount Filter -> PDF")
    print(report2.generate())

    # 3-мысал: User report + status filter + sorting + pdf export
    options3 = {
        "user_status": "VIP",
        "sort_by": "name",
        "export": "pdf"
    }
    report3 = create_report_dynamically("users", options3)
    print("\n[3] User Report -> Status Filter -> Sorting -> PDF")
    print(report3.generate())


def test_adapter_pattern():
    print("\n" + "=" * 60)
    print("ADAPTER PATTERN ТЕСТІ")
    print("=" * 60)

    services = ["internal", "external_a", "external_b", "external_c"]

    for service_name in services:
        print(f"\n--- Қызмет түрі: {service_name} ---")
        service = DeliveryServiceFactory.get_service(service_name)

        order_id = "101"
        weight = 2.5

        service.DeliverOrder(order_id)
        print(service.GetDeliveryStatus(order_id))
        print(f"Жеткізу бағасы: {service.CalculateDeliveryCost(order_id, weight)} тг")


if __name__ == "__main__":
    test_decorator_pattern()
    test_adapter_pattern()