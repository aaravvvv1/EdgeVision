"""Store native, already padded rectangles. Never consult a newer frame."""
from time import perf_counter_ns

from ..common.contracts import CropUpload
from ..common.geometry import validate_crop, crop_pixels
from .encoding import jpeg


def identity(frame, roi):
    return frame.camera_id, frame.frame_id, frame.admitted_ns, roi


class RegionStore:
    def __init__(self, byte_limit, capacity=32, clock=perf_counter_ns):
        if type(byte_limit) is not int or byte_limit < 1 or type(capacity) is not int or capacity < 1:
            raise ValueError("invalid limits")
        self.limit, self.capacity, self.clock = byte_limit, capacity, clock
        self.items = {}
        self.used = 0

    def drop(self, key):
        if key in self.items:
            self.used -= self.items.pop(key)[2].nbytes

    def purge(self):
        for key,(expires,_,_) in list(self.items.items()):
            if self.clock() >= expires:
                self.drop(key)

    def keep(self, frame, instruction, expires, cache):
        self.purge()
        key = identity(frame,instruction.roi_id)
        if key in self.items or self.clock() >= expires:
            raise ValueError("duplicate or expired instruction")
        x,y,r,b = validate_crop(instruction.rect,frame.original_size)
        pixels = cache.get(frame)
        if pixels.shape[1::-1] != frame.original_size:
            raise ValueError("shape mismatch")
        view = pixels[y:b,x:r]
        if len(self.items)>=self.capacity or self.used+view.nbytes>self.limit:
            return False
        copy = view.copy()
        copy.flags.writeable = False
        if self.clock() >= expires:
            return False
        self.items[key] = (expires,instruction.rect,copy)
        self.used += copy.nbytes
        return True

    def serve(self, frame, grant, high=95):
        self.purge()
        frame.require_same_frame(grant)
        roi, = grant.requests
        rect = crop_pixels(roi.bbox_norm,frame.original_size)
        item = self.items.get(identity(frame,roi.roi_id))
        meta = dict(camera_id=frame.camera_id,frame_id=frame.frame_id,
                    admitted_ns=frame.admitted_ns,roi_id=roi.roi_id,rect=rect)
        if item is None:
            return CropUpload(**meta,status="missing"),None
        expires,stored,pixels = item
        if stored != rect:
            raise ValueError("retained rectangle mismatch")
        data = jpeg(pixels,high)
        if self.clock() >= expires:
            return CropUpload(**meta,status="expired"),None
        if len(data)>roi.max_bytes:
            return CropUpload(**meta,status="oversized"),None
        return CropUpload(**meta,status="ok",encoded_size=pixels.shape[1::-1]),data
