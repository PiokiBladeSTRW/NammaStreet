from PIL import Image, ExifTags
import datetime

class ImageVerifier:
    def __init__(self):
        pass

    def is_valid_image(self, image_file ) -> bool:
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

        #if( not self.image_valid_time(formatted_original_datetime, formatted_datetime)):
        #   return 0
        
        # Location (stored in GPS IFD)
        gps_ifd = exif.get_ifd(ExifTags.IFD.GPSInfo)

    def image_valid_time(self, original_datetime: datetime.datetime, modified_datetime: datetime.datetime):
        pass
        

    def image_valid_location(self):
        pass