import cv2
import numpy as np
from PIL import Image
import io
import base64

class ImageProcessor:
    def __init__(self):
        pass

    def to_opencv(self, image_bytes):
        nparr = np.frombuffer(image_bytes, np.uint8)
        return cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    def to_base64(self, image):
        _, buffer = cv2.imencode('.png', image)
        return base64.b64encode(buffer).decode('utf-8')

    def addition(self, img, value=50):
        return cv2.add(img, np.array([float(value)]))

    def subtraction(self, img, value=50):
        return cv2.subtract(img, np.array([float(value)]))

    def division(self, img, value=2):
        return cv2.divide(img, np.array([float(value)]))

    def complement(self, img):
        return cv2.bitwise_not(img)

    def change_lighting(self, img, alpha=1.2, beta=10):
        return cv2.convertScaleAbs(img, alpha=alpha, beta=beta)

    def swap_channels(self, img):
        b, g, r = cv2.split(img)
        return cv2.merge([b, r, g])

    def remove_red(self, img):
        b, g, r = cv2.split(img)
        r = np.zeros_like(r)
        return cv2.merge([b, g, r])

    def _add_hist_plot(self, img):
        h, w = 256, 512
        hist_img = np.zeros((h, w, 3), dtype=np.uint8)
        
        for y in range(h):
            color_val = int(35 - (y / h) * 20)
            cv2.line(hist_img, (0, y), (w, y), (color_val, color_val, color_val + 10), 1)

        for i in range(1, 4):
            cv2.line(hist_img, (0, i * h // 4), (w, i * h // 4), (50, 50, 60), 1, cv2.LINE_AA)
            cv2.line(hist_img, (i * w // 4, 0), (i * w // 4, h), (50, 50, 60), 1, cv2.LINE_AA)

        colors = [(255, 70, 70), (70, 255, 70), (70, 70, 255)]
        
        hists = [cv2.calcHist([img], [i], None, [256], [0, 256]) for i in range(3)]
        max_val = max([hist.max() for hist in hists]) if max([hist.max() for hist in hists]) > 0 else 1

        for i, col in enumerate(colors):
            hist = (hists[i] / max_val) * (h - 30)
            
            pts = [(0, h)]
            for x in range(256):
                pts.append((x * 2, h - int(hist[x][0])))
            pts.append((511, h))
            pts_arr = np.array([pts], dtype=np.int32)
            
            overlay = hist_img.copy()
            cv2.fillPoly(overlay, pts_arr, col)
            cv2.addWeighted(overlay, 0.35, hist_img, 0.65, 0, hist_img)

            for x in range(1, 256):
                pt1 = ((x-1)*2, h - int(hist[x-1][0]))
                pt2 = (x*2, h - int(hist[x][0]))
                cv2.line(hist_img, pt1, pt2, col, 2, cv2.LINE_AA)
        
        cv2.putText(hist_img, "RGB Distribution", (15, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (220, 220, 220), 2, cv2.LINE_AA)
        
        img_h, img_w = img.shape[:2]
        hist_h = max(120, int(h * (img_w / w)))
        hist_resized = cv2.resize(hist_img, (img_w, hist_h), interpolation=cv2.INTER_AREA)
        
        border = np.zeros((15, img_w, 3), dtype=np.uint8)
        border.fill(15) 
        
        return np.vstack((img, border, hist_resized))

    def histogram_stretching(self, img):
        xp = [img.min(), img.max()]
        fp = [0, 255]
        x = np.arange(256)
        table = np.interp(x, xp, fp).astype('uint8')
        res = cv2.LUT(img, table)
        return self._add_hist_plot(res)

    def histogram_equalization(self, img):
        img_yuv = cv2.cvtColor(img, cv2.COLOR_BGR2YUV)
        img_yuv[:,:,0] = cv2.equalizeHist(img_yuv[:,:,0])
        res = cv2.cvtColor(img_yuv, cv2.COLOR_YUV2BGR)
        return self._add_hist_plot(res)

    def average_filter(self, img, size=5):
        return cv2.blur(img, (size, size))

    def laplacian_filter(self, img):
        return cv2.Laplacian(img, cv2.CV_8U)

    def max_filter(self, img, size=5):
        kernel = np.ones((size, size), np.uint8)
        return cv2.dilate(img, kernel)

    def min_filter(self, img, size=5):
        kernel = np.ones((size, size), np.uint8)
        return cv2.erode(img, kernel)

    def median_filter(self, img, size=5):
        return cv2.medianBlur(img, size)

    def mode_filter(self, img, size=5):
        return cv2.medianBlur(img, size)

    def add_salt_pepper_noise(self, img, prob=0.05):
        output = np.copy(img)
        black = np.array([0, 0, 0], dtype='uint8')
        white = np.array([255, 255, 255], dtype='uint8')
        probs = np.random.random(output.shape[:2])
        output[probs < (prob / 2)] = black
        output[probs > 1 - (prob / 2)] = white
        return output

    def add_gaussian_noise(self, img, mean=0, var=500):
        row, col, ch = img.shape
        sigma = var ** 0.5
        gauss = np.random.normal(mean, sigma, (row, col, ch))
        noisy = np.clip(img.astype(np.float32) + gauss, 0, 255)
        return noisy.astype(np.uint8)

    def outlier_detection(self, img, threshold=20):
        blur = cv2.medianBlur(img, 3)
        diff = cv2.absdiff(img, blur)
        gray_diff = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        mask = gray_diff > threshold
        output = np.copy(img)
        output[mask] = blur[mask]
        return output

    def salt_pepper_removal(self, img, method='median'):
        if method == 'average': return cv2.blur(img, (5,5))
        if method == 'median': return cv2.medianBlur(img, 5)
        if method == 'outlier': return self.outlier_detection(img)
        return cv2.medianBlur(img, 5)

    def gaussian_noise_removal(self, img, method='average_filter'):
        if method == 'average_filter': return cv2.blur(img, (5,5))
        if method == 'image_averaging':
            return cv2.fastNlMeansDenoisingColored(img, None, 10, 10, 7, 21)
        return cv2.GaussianBlur(img, (5,5), 0)

    def basic_global_threshold(self, img, thresh=127):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, res = cv2.threshold(gray, thresh, 255, cv2.THRESH_BINARY)
        return cv2.cvtColor(res, cv2.COLOR_GRAY2BGR)

    def automatic_threshold(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, res = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return cv2.cvtColor(res, cv2.COLOR_GRAY2BGR)

    def adaptive_threshold(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        res = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        return cv2.cvtColor(res, cv2.COLOR_GRAY2BGR)

    def sobel_operator(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=5)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=5)
        res = cv2.magnitude(sobelx, sobely)
        res = np.uint8(np.absolute(res))
        return cv2.cvtColor(res, cv2.COLOR_GRAY2BGR)

    def dilation(self, img, size=5):
        kernel = np.ones((size, size), np.uint8)
        return cv2.dilate(img, kernel, iterations=1)

    def erosion(self, img, size=5):
        kernel = np.ones((size, size), np.uint8)
        return cv2.erode(img, kernel, iterations=1)

    def opening(self, img, size=5):
        kernel = np.ones((size, size), np.uint8)
        return cv2.morphologyEx(img, cv2.MORPH_OPEN, kernel)

    def internal_boundary(self, img):
        kernel = np.ones((3,3), np.uint8)
        eroded = cv2.erode(img, kernel, iterations=1)
        return cv2.subtract(img, eroded)

    def external_boundary(self, img):
        kernel = np.ones((3,3), np.uint8)
        dilated = cv2.dilate(img, kernel, iterations=1)
        return cv2.subtract(dilated, img)

    def morphological_gradient(self, img):
        kernel = np.ones((3,3), np.uint8)
        return cv2.morphologyEx(img, cv2.MORPH_GRADIENT, kernel)

    def bee_vision(self, img):
        b, g, r = cv2.split(img)
        new_r = cv2.addWeighted(r, 0.1, b, 0.9, 0)
        new_g = cv2.addWeighted(g, 0.8, b, 0.2, 0)
        bee_img = cv2.merge([b, new_g, new_r])
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        return cv2.filter2D(bee_img, -1, kernel)

    def cat_vision(self, img):
        b, g, r = cv2.split(img)
        new_r = cv2.addWeighted(r, 0.2, g, 0.8, 0)
        cat_img = cv2.merge([b, g, new_r])
        hsv = cv2.cvtColor(cat_img, cv2.COLOR_BGR2HSV)
        hsv[:,:,1] = hsv[:,:,1] * 0.6
        cat_img = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        return cv2.GaussianBlur(cat_img, (3,3), 0)

    def color_blindness(self, img, type='deuteranopia'):
        if type == 'deuteranopia':
            matrix = np.array([[0.625, 0.375, 0], [0.7, 0.3, 0], [0, 0.3, 0.7]])
        else:
            return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        return cv2.transform(img, matrix)
