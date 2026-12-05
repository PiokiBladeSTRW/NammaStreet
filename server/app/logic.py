from PIL import Image, ExifTags
import datetime

class ImageVerifier:
    def __init__(self):
        pass

    def is_valid_image(self, image_file, lat: float, lng:float) -> bool:
        image = Image.open(image_file)
        exif = image.getexif()

        # IFD -> Image File Directory: Allows pointing to sub-directories in Image EXIFs

        # Timestamps (stored in Camera IFD)
        DateTimeOriginal_id = 34665
        DateTime_id = 306

        camera_ifd = exif.get_ifd(ExifTags.IFD.Exif)
        raw_original_datetime = camera_ifd.get(DateTimeOriginal_id)
        raw_datetime= camera_ifd.get(DateTime_id)

        formatted_original_datetime = datetime.strptime(raw_original_datetime, "%Y:%m:%d %H:%M:%s")
        formatted_datetime = datetime.strptime(raw_datetime, "%Y:%m:%d %H:%M:%s")

        if( not self.image_valid_time(formatted_original_datetime, formatted_datetime)):
           return 0
        
        # Location (stored in GPS IFD) -> 1-> N/S, 2-> DMS, 3-> W/E, 4 -> DMS
        gps_ifd = exif.get_ifd(ExifTags.IFD.GPSInfo)
        img_lat = self.location_dms_to_decimal(gps_ifd[2], gps_ifd[1])
        img_lng = self.location_dms_to_decimal(gps_ifd[4], gps_ifd[3])

    def image_valid_time(self, original_datetime: datetime.datetime, modified_datetime: datetime.datetime):
        
        # Check for Time difference between Original and Modified
        if( modified_datetime - original_datetime > datetime.timedelta(minutes=30)):
            return 0

        # Check for Time difference between Original and Modified
        if( original_datetime - datetime.now().strftime("%Y:%m:%d %H:%M:%s") > datetime.timedelta(hours=5)):
            return 0

        return 1

    def location_dms_to_decimal(self, dms: tuple, reference: str):
        degree, minute, second = dms
        decimal_val = float(degree) + float(minute)/60 + float(second)/3600

        if(reference in ('S', 'W')):
            decimal_val = -decimal_val

        return round(decimal_val, 6)
        

    def image_valid_location(self, lat:float, lng:float, img_lat:float, img_lng:float):
        # Distance Between given Co-ordinates handling
        pass