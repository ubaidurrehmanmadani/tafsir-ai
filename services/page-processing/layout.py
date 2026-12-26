"""Conservative page transforms and editable layout proposals."""
import cv2 as cv
import numpy as np

cv.setNumThreads(2)


def masks(image):
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    h, s, v = cv.split(cv.cvtColor(image, cv.COLOR_BGR2HSV))
    ink = cv.adaptiveThreshold(gray, 255, cv.ADAPTIVE_THRESH_GAUSSIAN_C,
                               cv.THRESH_BINARY_INV, 31, 13)
    color = (s > 45) & (v > 45) & (ink > 0)
    return ink, (((h < 14) | (h > 165)) & color), ((h > 88) & (h < 145) & color)


def project(points, matrix):
    return cv.perspectiveTransform(np.float32([points]), matrix)[0].round(2).tolist()


def suggest(image):
    h, w = image.shape[:2]
    frame = np.float32([[0, 0], [w-1, 0], [w-1, h-1], [0, h-1]])
    gray = cv.GaussianBlur(cv.cvtColor(image, cv.COLOR_BGR2GRAY), (9, 9), 0)
    _, light = cv.threshold(gray, 0, 255, cv.THRESH_BINARY+cv.THRESH_OTSU)
    contours, _ = cv.findContours(light, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    corners = frame.copy()

    if contours:
        contour = max(contours, key=cv.contourArea)
        poly = cv.approxPolyDP(contour, .02*cv.arcLength(contour, True), True)
        if len(poly) == 4 and cv.isContourConvex(poly):
            quad = poly.reshape(4, 2)
            candidate = np.float32([quad[np.argmin(np.linalg.norm(quad-p, axis=1))] for p in frame])
            if cv.contourArea(candidate) > .70*h*w:
                corners = candidate
    if np.array_equal(corners, frame):
        for axis, plane in enumerate((gray, gray.T)):
            length = plane.shape[1]
            if length < 200:
                continue
            for side, pair in [(1,(0,3)), (-1,(1,2))]:
                if axis:
                    pair = (0,1) if side == 1 else (3,2)
                samples = []
                for band in np.array_split(plane[:,::side], 16)[2:-2]:
                    profile = np.percentile(band, 75, axis=0)
                    delta = profile[10:length//3] - profile[:length//3-10]
                    pos = int(np.argmax(delta))
                    outside = profile[max(0,pos-14):pos+1]
                    contrast = profile[pos+10] - np.median(outside)
                    samples.append(pos+5 if delta[pos] > 16 and contrast > 12 else np.nan)
                valid = np.isfinite(samples)
                if valid.sum() < 7:
                    continue
                y = np.arange(2,14)[valid]+.5
                x = np.array(samples)[valid]
                # Reject isolated notebook rules and shadows before extrapolating.
                slopes = [(x[j]-x[i])/(y[j]-y[i]) for j in range(len(x)) for i in range(j)]
                slope = np.median(slopes)
                intercept = np.median(x-slope*y)
                keep = np.abs(x-intercept-slope*y) < .018*length
                if keep.sum() < 7:
                    continue
                fit = np.polyfit(y[keep],x[keep],1)
                edges = np.clip(np.polyval(fit,[0,16])-2,0,length//3)
                corners[list(pair),axis] = edges if side == 1 else length-1-edges
    return corners.round().astype(int).tolist()


def rectify(image, points):
    h, w = image.shape[:2]
    quad = np.asarray(points, dtype=np.float32)
    if (quad.shape != (4,2) or not np.isfinite(quad).all() or np.any(quad < 0)
            or np.any(quad > [w-1,h-1]) or not cv.isContourConvex(quad)
            or cv.contourArea(quad, oriented=True) < w*h*.04):
        raise ValueError("Choose four distinct clockwise corners inside the image")
    edges = np.linalg.norm(np.roll(quad, -1, axis=0)-quad, axis=1)
    width, height = np.ceil(np.maximum(edges[:2],edges[2:])).astype(int)+1
    if min(edges)<32 or width*height > 16_000_000:
        raise ValueError("Invalid crop dimensions")
    frame = np.float32([[0,0],[width-1,0],[width-1,height-1],[0,height-1]])
    matrix = cv.getPerspectiveTransform(quad, frame)
    return cv.warpPerspective(image, matrix, (int(width),int(height))), matrix


def normalize(image, points=None):
    corners = suggest(image) if points is None else points
    rectified, matrix = rectify(image, corners)
    h, w = rectified.shape[:2]
    warnings = ["review_layout", "dewarp_and_denoise_disabled"]
    ink = masks(rectified)[0]
    lines = cv.HoughLinesP(ink, 1, np.pi/360, max(25, w//15),
                           minLineLength=w//7, maxLineGap=w//50)
    angles = [] if lines is None else [np.degrees(np.arctan2(y2-y, x2-x))
                                       for x,y,x2,y2 in lines.reshape(-1, 4) if x2 > x]
    valid = [a for a in angles if abs(a) < 8]
    angle = float(np.median(valid)) if len(valid) >= 5 else 0.
    if abs(angle) > .25:
        rotation = cv.getRotationMatrix2D((w/2, h/2), angle, 1)
        width, height = np.ceil(np.abs(rotation[:,:2]) @ [w,h]).astype(int)
        rotation[:,2] += [(width-w)/2, (height-h)/2]
        matrix = np.vstack([rotation, [0,0,1]]) @ matrix
        rectified = cv.warpAffine(rectified, rotation, (int(width), int(height)),
                                       borderValue=(255,)*3)
    else:
        angle = 0.
    return rectified, matrix, corners, angle, warnings


def runs(active):
    edges = np.flatnonzero(np.diff(np.r_[0, active, 0]))
    return edges.reshape(-1, 2)


def segment(ink, red):
    h, w = ink.shape
    density = np.count_nonzero(ink, axis=1).astype(float)
    scale = max(1., w/1080)
    smooth = cv.GaussianBlur(density[:,None], (1, 0), 5*scale).ravel()
    peaks = np.where((smooth[1:-1] > smooth[:-2]) & (smooth[1:-1] >= smooth[2:])
                     & (smooth[1:-1] > w*.012))[0]+1
    centers = []
    for p in sorted(peaks, key=lambda i: -smooth[i]):
        if all(abs(p-q) > 26*scale for q in centers):
            centers.append(int(p))
    centers.sort()
    cuts = [0]
    for a,b in zip(centers, centers[1:]):
        start, end = a+(b-a)//4, b-(b-a)//4
        cuts.append(int(start+np.argmin(density[start:end])))
    cuts.append(h)
    for i, center in enumerate(centers):
        top = max(cuts[i], center-int(45*scale))
        bottom = min(cuts[i+1], center+int(35*scale))
        band = ink[top:bottom]
        active = np.count_nonzero(band, axis=0) > 0
        xs = np.flatnonzero(active)
        if not len(xs):
            continue
        left, right = int(xs[0]), int(xs[-1])+1
        gaps = [(b-a, (a+b)//2) for a,b in runs(~active)
                if w*.28 < a < b < w*.72 and b-a > .045*w]
        spans = [(left, right, "full")]
        if gaps and left < .28*w and right > .72*w:
            split = int(max(gaps)[1])
            spans = [(split, right, "right"), (left, split, "left")]
        for x, end, side in spans:
            yy, xx = np.nonzero(band[:,x:end])
            if len(xx) < 10:
                continue
            box = [max(0, x+int(xx.min())-3), max(0, top+int(yy.min())-4),
                   min(w, x+int(xx.max())+4), min(h, top+int(yy.max())+5)]
            kind = "text"
            if red[top:bottom,x:end].sum() > len(xx)*.28:
                kind = "heading_candidate"
            elif end < w*.22 or x > w*.78:
                kind = "margin_candidate"
            yield box, side, kind


def preview(page, ink):
    """Estimate smooth vertical offsets from local projection profiles for review only."""
    h, w = ink.shape
    limit = max(2, round(w*.012))
    profiles = [part.mean(axis=1) for part in np.array_split(ink, 8, axis=1)]
    reference = profiles[3]
    offsets = []
    for profile in profiles:
        scores = cv.matchTemplate(profile.astype("float32")[:,None],
                                  reference[limit:-limit].astype("float32")[:,None],
                                  cv.TM_CCOEFF_NORMED)
        offsets.append(int(np.argmax(scores))-limit if scores.max() > .45 and profile.std() else 0)
    shift = cv.resize(np.float32([offsets]), (w,1), interpolation=cv.INTER_CUBIC)
    yy, xx = np.indices((h,w), dtype=np.float32)
    curved = cv.remap(page, xx, yy+shift, cv.INTER_LINEAR, borderValue=(255,)*3)
    return cv.bilateralFilter(curved, 5, 12, 3), offsets
