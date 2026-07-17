import zipfile

zip_path = r"C:\Users\babud\Desktop\OCR.zip"
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    namelist = zip_ref.namelist()
    test_images = [name for name in namelist if "data/test/images" in name and name.endswith((".jpg", ".png", ".jpeg"))]
    print(f"Total test images in zip: {len(test_images)}")
    print("First 15 test images:")
    for img in test_images[:15]:
        print(img)
