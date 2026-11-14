from PIL import Image

# Let's crop the subtitle region of ref_1.0s.jpg and ref_3.5s.jpg to see how subtitles are styled in the reference video
im1 = Image.open('references/inspect_cuts/ref_1.0s.jpg')
# crop bottom 30%
sub1 = im1.crop((0, int(1280 * 0.70), 720, int(1280 * 0.95)))
sub1.save('references/inspect_cuts/sub_sample_ref1.jpg')

im3 = Image.open('references/inspect_cuts/ref_3.5s.jpg')
sub3 = im3.crop((0, int(1280 * 0.70), 720, int(1280 * 0.95)))
sub3.save('references/inspect_cuts/sub_sample_ref3.jpg')
print("Cropped subtitle samples from reference video")

