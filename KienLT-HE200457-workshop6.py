import cv2
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np

class ImageStitcherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Document & Whiteboard Image Stitching")
        self.root.geometry("800x600")
        
        self.image_paths = []
        self.stitched_image = None
        
        # --- GUI Elements ---
        self.top_frame = tk.Frame(self.root)
        self.top_frame.pack(pady=10)
        
        # Nút chọn ảnh bằng chuột
        self.btn_select = tk.Button(self.top_frame, text="1. Select Images", command=self.select_images, width=20, bg="lightblue")
        self.btn_select.grid(row=0, column=0, padx=10)
        
        # Nút thực hiện ghép ảnh
        self.btn_stitch = tk.Button(self.top_frame, text="2. Stitch Images", command=self.stitch_images, width=20, bg="lightgreen")
        self.btn_stitch.grid(row=0, column=1, padx=10)
        
        # Nút lưu ảnh kết quả
        self.btn_save = tk.Button(self.top_frame, text="3. Save Result", command=self.save_image, width=20, bg="lightcoral")
        self.btn_save.grid(row=0, column=2, padx=10)
        
        self.lbl_status = tk.Label(self.root, text="Please select multiple overlapping images.", fg="blue")
        self.lbl_status.pack(pady=5)
        
        # Vùng hiển thị ảnh
        self.canvas = tk.Canvas(self.root, bg="gray")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
    def select_images(self):
        # Mở hộp thoại để người dùng dùng chuột chọn nhiều file ảnh
        filetypes = (("Image files", "*.jpg *.jpeg *.png"), ("All files", "*.*"))
        self.image_paths = filedialog.askopenfilenames(title="Select Document Parts", filetypes=filetypes)
        
        if len(self.image_paths) < 2:
            messagebox.showwarning("Warning", "You need to select at least 2 images for stitching!")
            self.lbl_status.config(text="Not enough images selected.")
        else:
            self.lbl_status.config(text=f"Selected {len(self.image_paths)} images. Ready to stitch.")
            
    def stitch_images(self):
        if len(self.image_paths) < 2:
            messagebox.showerror("Error", "Please select at least 2 images first.")
            return
            
        self.lbl_status.config(text="Stitching in progress... Please wait.")
        self.root.update()
        
        # Đọc ảnh từ các đường dẫn
        images = []
        for path in self.image_paths:
            img = cv2.imread(path)
            if img is not None:
                images.append(img)
                
        # Khởi tạo thuật toán Stitcher
        # SCANS mode đặc biệt hiệu quả cho quét tài liệu phẳng (document scanning)
        stitcher = cv2.Stitcher_create(cv2.Stitcher_SCANS)
        
        # Thực hiện ghép
        status, stitched = stitcher.stitch(images)
        
        if status == cv2.Stitcher_OK:
            self.stitched_image = stitched
            self.lbl_status.config(text="Stitching successful!")
            self.display_image(stitched)
        else:
            # Xử lý các mã lỗi của OpenCV
            error_msg = "Unknown Error"
            if status == cv2.Stitcher_ERR_NEED_MORE_IMGS:
                error_msg = "Need more overlapping images."
            elif status == cv2.Stitcher_ERR_HOMOGRAPHY_EST_FAIL:
                error_msg = "Homography estimation failed. Not enough matching features."
            elif status == cv2.Stitcher_ERR_CAMERA_PARAMS_ADJUST_FAIL:
                error_msg = "Camera parameters adjust failed."
                
            self.lbl_status.config(text=f"Stitching failed: {error_msg}")
            messagebox.showerror("Stitch Error", f"Cannot stitch images.\nReason: {error_msg}")

    def display_image(self, cv_img):
        # Chuyển đổi BGR sang RGB để hiển thị đúng màu trên Tkinter
        cv_img_rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        
        # Tính toán kích thước để vừa với khung hình (Canvas)
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        img_h, img_w = cv_img_rgb.shape[:2]
        scale = min(canvas_width/img_w, canvas_height/img_h)
        new_w, new_h = int(img_w * scale), int(img_h * scale)
        
        resized_img = cv2.resize(cv_img_rgb, (new_w, new_h))
        
        # Chuyển thành định dạng ảnh của Tkinter
        pil_img = Image.fromarray(resized_img)
        self.tk_img = ImageTk.PhotoImage(image=pil_img)
        
        # Hiển thị lên Canvas
        self.canvas.delete("all")
        self.canvas.create_image(canvas_width//2, canvas_height//2, anchor=tk.CENTER, image=self.tk_img)

    def save_image(self):
        if self.stitched_image is None:
            messagebox.showwarning("Warning", "No stitched image to save!")
            return
            
        save_path = filedialog.asksaveasfilename(defaultextension=".jpg", 
                                                 filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png")],
                                                 title="Save Stitched Image")
        if save_path:
            cv2.imwrite(save_path, self.stitched_image)
            self.lbl_status.config(text=f"Image saved to: {save_path}")
            messagebox.showinfo("Success", "Stitched image saved successfully!")

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageStitcherApp(root)
    root.mainloop()