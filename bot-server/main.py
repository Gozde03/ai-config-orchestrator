import argparse
import uvicorn
from app import create_app

# Factory Pattern ile uygulamayı alıyoruz
app = create_app()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--listen", default="0.0.0.0:5003")
    args = parser.parse_args()
    
    # Adresi ayrıştır
    host, port = args.listen.rsplit(":", 1)
    
    # Orijinal log seviyesini koruyarak başlat
    uvicorn.run(app, host=host, port=int(port), log_level="info")

if __name__ == "__main__":
    main()