import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2 as cv
import numpy as np
from fastapi.testclient import TestClient
from PIL import Image

from api import app
from ingest import dimensions, pages
from layout import masks, normalize, project, segment
from pipeline import run


class Checks(unittest.TestCase):
    def test_columns_and_marks(self):
        image = np.full((600, 1000, 3), 255, np.uint8)
        for y in (100, 165):
            for x in (60, 580):
                cv.rectangle(image, (x,y), (x+300,y+6), (200,0,0), -1)
                cv.circle(image, (x+50,y-10), 2, (0,0,200), -1)
        ink, red, blue = masks(image)
        self.assertTrue(red[90,110] and blue[100,60])
        lines = list(segment(ink, red))
        self.assertEqual([s for _,s,_ in lines], ["right","left"]*2)
        self.assertLessEqual(lines[0][0][1], 88)

    def test_transform(self):
        image = np.zeros((600,800,3), np.uint8)
        quad = np.int32([[25,45],[750,20],[770,570],[40,550]])
        cv.fillConvexPoly(image, quad, (255,)*3)
        _, matrix, _, _, _ = normalize(image)
        self.assertFalse(np.allclose(matrix, np.eye(3)))
        back = project(project(quad, matrix), np.linalg.inv(matrix))
        self.assertLess(np.max(np.abs(quad-back)), 2)

    def test_documents(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "two.pdf"
            page = Image.new("RGB", (150,150), "white")
            page.save(path, save_all=True, append_images=[page])
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            result = run(digest, path, Path(tmp))
            self.assertEqual(len(result["pages"]), 2)
            self.assertEqual(run(digest, path, Path(tmp)), result)
            self.assertIn("crop_required", result["pages"][0]["warnings"])
            path.write_bytes(b"broken")
            with self.assertRaises(ValueError):
                list(pages(path, digest))
            with self.assertRaises(Exception):
                list(pages(path, hashlib.sha256(b"broken").hexdigest()))
            with self.assertRaises(ValueError):
                dimensions(8000,8000)

    @patch.dict(os.environ, TAFSIR_TOKEN="x"*32)
    def test_auth(self):
        client = TestClient(app)
        url = "/documents/{}/process"
        self.assertEqual(client.post(url.format("a"*64)).status_code, 401)
        client.headers["authorization"] = "Bearer " + "x"*32
        self.assertEqual(client.post(url.format("..%2Fsecret")).status_code, 404)
        self.assertEqual(client.post(url.format("bad")).status_code, 400)

    def test_skew_and_dots(self):
        image = np.full((600, 800, 3), 255, np.uint8)
        for y in range(60, 540, 45):
            cv.line(image, (60,y), (720,y+30), (180,0,0), 3)
            cv.circle(image, (100,y-9), 2, (0,0,190), -1)
        page, matrix, _, angle, _ = normalize(image)
        self.assertGreater(angle, 1)
        red = masks(page)[1]
        for y in range(60, 540, 45):
            x, row = np.rint(project([[100,y-9]], matrix)[0]).astype(int)
            self.assertTrue(red[row-2:row+3,x-2:x+3].any())

    def test_limit_and_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/"raw").mkdir()
            path = folder/"large.png"
            path.write_bytes(b"1234")
            with patch("ingest.MAX_BYTES", 3), self.assertRaises(ValueError):
                list(pages(path, hashlib.sha256(b"1234").hexdigest()))
            (folder/"alias.png").symlink_to(path)
            from ingest import inventory
            with patch("ingest.SOURCE", folder), self.assertRaises(ValueError):
                inventory()

    def test_browser_status(self):
        response = TestClient(app).get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("API online", response.text)
        self.assertIn("text/html", response.headers["content-type"])

    def test_crop_gate(self):
        import crop_ui
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "page.png"
            image = np.full((200,300,3), (0,0,255), np.uint8)
            image[20:180,30:160] = 255
            cv.imwrite(str(source), image)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            run(digest, source, root)
            client = TestClient(app)
            self.assertEqual(client.get("/crop").status_code, 401)
            client.headers["authorization"] = "Bearer " + crop_ui.code
            with patch("crop_ui.PRIVATE", root), patch("crop_ui.inventory", return_value={digest:source}):
                item = client.get("/crop").json()[0]
                url = "/crop/"+item["key"]
                auto = client.get(url+"/auto")
                self.assertEqual(auto.status_code, 200)
                self.assertEqual(len(auto.json()), 4)
                self.assertEqual(client.post(url+"/preview", json=auto.json()).status_code, 200)
                self.assertEqual(client.get(url+"/overlay").status_code, 404)
                quad = [[30,20],[159,20],[159,179],[30,179]]
                self.assertEqual(client.post(url+"/confirm", json=quad[:3]).status_code, 422)
                preview = client.post(url+"/preview", json=quad)
                decoded = cv.imdecode(np.frombuffer(preview.content, np.uint8),1)
                self.assertEqual(decoded.shape, (160,130,3))
                self.assertTrue(np.all(decoded == 255))
                self.assertEqual(client.get(url+"/overlay").status_code,404)
                self.assertEqual(client.post(url+"/confirm", json=quad).status_code,200)
                self.assertEqual(client.get(url+"/overlay").status_code,200)
                self.assertEqual(run(digest, source, root)["pages"][0]["corners"],quad)
