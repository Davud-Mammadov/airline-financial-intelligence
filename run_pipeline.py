from python.extract import extract
from python.transform import transform
from python.load import load
from python.visuals import render

if __name__ == "__main__":
    extract()
    load(transform())
    render()
