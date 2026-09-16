from datetime import datetime


def data_hoje():
    return datetime.now().strftime("%d/%m/%Y")