from PIL import Image, ExifTags
from pathlib import Path
from datetime import datetime
import math, json
from shapely.geometry import shape, Point


def haversine_distance(lat1: float, lat2:float, lng1: float, lng2:float):
    R = 6371000

    diff_lat = math.radians(lat2 - lat1)
    diff_lng = math.radians(lng2 - lng1)

    # Haversine Formula a = sin^2(d_lat / 2) + cos (lat_1) cos(lat_2) sin^2(d_lng/2) ; c = 2 arcsin(a^(1/2)) [arctan2 for higher precision]
    a = (math.sin(diff_lat/2))**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * (math.sin(diff_lng/2))**2
    c = 2 * math.atan2( math.sqrt(a), math.sqrt(1-a))

    return R * c

class ImageVerifier:
    def __init__(self):
        pass

    def is_valid_image(self, image_file, lat: float, lng:float) -> bool:
        image = Image.open(image_file)
        exif = image.getexif()

        # IFD -> Image File Directory: Allows pointing to sub-directories in Image EXIFs

        # Timestamps (stored in Camera IFD)
        DateTimeOriginal_id = 36867
        DateTime_id = 306

        camera_ifd = exif.get_ifd(ExifTags.IFD.Exif)
        raw_original_datetime = camera_ifd.get(DateTimeOriginal_id)
        raw_datetime= exif.get_ifd(DateTime_id)

        # In case of Stripped EXIF
        if not raw_original_datetime or not raw_datetime:
            return 0

        formatted_original_datetime = datetime.strptime(raw_original_datetime, "%Y:%m:%d %H:%M:%s")
        formatted_datetime = datetime.strptime(raw_datetime, "%Y:%m:%d %H:%M:%s")

        if( not self.image_valid_time(formatted_original_datetime, formatted_datetime)):
           return 0
        
        # Location (stored in GPS IFD) -> 1-> N/S, 2-> DMS, 3-> W/E, 4 -> DMS

        gps_ifd = exif.get_ifd(ExifTags.IFD.GPSInfo)

        # In Case of Stripped EXIF  
        if( not all(k in gps_ifd for k in (1,2,3,4))):
            return 0
        
        img_lat = self.location_dms_to_decimal(gps_ifd[2], gps_ifd[1])
        img_lng = self.location_dms_to_decimal(gps_ifd[4], gps_ifd[3])

        if( not self.image_valid_location(lat, img_lat, lng, img_lng)) :
            return 0

        return 1

    def image_valid_time(self, original_datetime: datetime.datetime, modified_datetime: datetime.datetime):
        
        # Check for Time difference between Original and Modified [10 second for testing so we can show]
        if( modified_datetime - original_datetime > datetime.timedelta(seconds=10)):
            return 0

        # Check for Time difference between Original and Modified
        if( datetime.now() - original_datetime > datetime.timedelta(hours=5)):
            return 0

        return 1

    def location_dms_to_decimal(self, dms: tuple, reference: str):
        degree, minute, second = dms
        decimal_val = float(degree) + float(minute)/60 + float(second)/3600

        if(reference in ('S', 'W')):
            decimal_val = -decimal_val

        return round(decimal_val, 6)
        

    def image_valid_location(self, lat:float, img_lat:float, lng:float, img_lng:float):
        if( haversine_distance (lat, img_lat, lng, img_lng) > 500):
            return 0

        return 1

class WardHandler:
    def __init__(self):
        self.DATA_DIR = Path(__file__).parent.parent.parent / "data/bengaluru_wards.geojson"
        self.WARDS = []

        with open(self.DATA_DIR, encoding="utf-8") as f:
            self.WARDS = [(shape(ft["geometry"]), ft["properties"])
                    for ft in json.load(f)["features"]]

    def obtain_ward(self, lat, lng):
        return 10

    def find_ward(self,lat, lon):
        point = Point(lon, lat)
        for polygon, props in self.WARDS:
            if polygon.intersects(point):
                return {
                    "ward_id": props["ward_id"],
                    "ward": props["ward_name"],
                    "corporation": props["Corporation"],
                }
        return None   