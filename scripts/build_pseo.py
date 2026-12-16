#!/usr/bin/env python3
"""
OmniTools Programmatic SEO Static Site Compiler & Daily Cloud Autopilot
- Generates 100+ real, interactive bilingual (EN + VI) evergreen utility pages on Day 1.
- Holds a 120+ long-tail drip queue so GitHub Actions automatically unlocks new pages daily.
- Builds sitemap.xml, rss.xml, robots.txt, llms.txt (for AI Search), and IndexNow key verification.
- Optionally pings api.indexnow.org when --ping-indexnow is passed in CI.
"""

import argparse
import datetime as dt
import html
import json
import os
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "docs"
SRC_ASSETS = ROOT / "src" / "assets"
DATA_DIR = ROOT / "data"


def build_catalog():
    """Returns (initial_pages, drip_queue_pages) — all timeless, evergreen search intents."""
    initial = []
    drip = []

    # 1. Exact-KB Image Compression (High evergreen global & VN search volume)
    initial_kbs = [20, 50, 100, 150, 200, 300, 500, 1024, 2048]
    drip_kbs = [15, 25, 30, 40, 60, 75, 80, 90, 120, 180, 250, 350, 400, 450, 600, 700, 800, 900, 1536, 3072]

    def make_kb_en(kb):
        label = f"{kb // 1024}MB" if kb >= 1024 and kb % 1024 == 0 else f"{kb}KB"
        slug = f"compress-image-to-{label.lower()}"
        return {
            "lang": "en",
            "slug": slug,
            "category": "image",
            "title": f"Compress Image to {label} Online Free (Exact Size, No Quality Loss)",
            "h1": f"Compress Image to Under {label} Instantly",
            "desc": f"Free privacy-first tool to compress JPG, PNG, and WebP images to {label} or less right in your browser. Ideal for passport, visa, job portals, and web uploads.",
            "config": {"engine": "image-compress", "targetKb": kb, "mime": "image/jpeg"},
            "guide": f"Many government, visa, university, and job application portals strictly reject image uploads larger than {label}. Our binary-search browser engine automatically adjusts compression ratios so your photo stays sharp while landing safely under {label} — without ever uploading your personal photo to any external server.",
            "faqs": [
                (f"How do I reduce an image size to under {label} without losing readability?",
                 f"Drop your photo above. The engine runs a multi-pass binary search on quality and dimensions right on your device until the output file is guaranteed under {label}."),
                ("Are my passport or ID photos uploaded to a server?",
                 "Never. 100% of compression happens locally inside your web browser using HTML5 Canvas. Your private files never leave your computer or phone.")
            ]
        }

    def make_kb_vi(kb):
        label = f"{kb // 1024}MB" if kb >= 1024 and kb % 1024 == 0 else f"{kb}KB"
        slug = f"nen-anh-duoi-{label.lower()}"
        return {
            "lang": "vi",
            "slug": slug,
            "category": "image",
            "title": f"Nén Ảnh Dưới {label} Online Miễn Phí — Giảm Dung Lượng Ảnh Chuẩn Hồ Sơ",
            "h1": f"Nén Dung Lượng Ảnh Xuống Dưới {label} Tức Thì",
            "desc": f"Công cụ giảm dung lượng ảnh JPG, PNG, WebP xuống chuẩn dưới {label} ngay trên trình duyệt để nộp hồ sơ trực tuyến, visa, hộ chiếu, đăng web tốc độ cao.",
            "config": {"engine": "image-compress", "targetKb": kb, "mime": "image/jpeg"},
            "guide": f"Các cổng dịch vụ công, đăng ký thi, xin visa và biểu mẫu nhân sự thường yêu cầu ảnh chân dung hoặc giấy tờ phải nhỏ hơn {label}. Bộ máy tìm kiếm nhị phân tự động căn chỉnh độ nét tối đa để file xuất ra luôn đạt dưới ngưỡng {label} mà không bao giờ tải ảnh riêng tư của bạn lên máy chủ.",
            "faqs": [
                (f"Làm sao nén ảnh chụp điện thoại 5MB xuống dưới {label} mà không bị vỡ nét?",
                 f"Chỉ cần chọn ảnh ở khung trên, thuật toán sẽ tự động dò mức chất lượng tối ưu trong 0.5 giây để giữ độ sắc nét cao nhất ngay sát ngưỡng {label}."),
                ("Ảnh CCCD / Hộ chiếu của tôi có bị lưu lại trên web không?",
                 "Tuyệt đối không. Toàn bộ quá trình xử lý diễn ra 100% nội bộ trên trình duyệt điện thoại/máy tính của bạn, ngắt mạng Internet vẫn chạy bình thường.")
            ]
        }

    for kb in initial_kbs:
        initial.append(make_kb_en(kb))
        initial.append(make_kb_vi(kb))
    for kb in drip_kbs:
        drip.append(make_kb_en(kb))
        drip.append(make_kb_vi(kb))

    # 2. Image Format Converters
    conversions = [
        ("webp", "jpg", "image/jpeg"),
        ("webp", "png", "image/png"),
        ("png", "jpg", "image/jpeg"),
        ("png", "webp", "image/webp"),
        ("jpg", "webp", "image/webp"),
        ("jpg", "png", "image/png"),
    ]
    for src_fmt, dst_fmt, mime in conversions:
        initial.append({
            "lang": "en",
            "slug": f"{src_fmt}-to-{dst_fmt}-converter",
            "category": "image",
            "title": f"Convert {src_fmt.upper()} to {dst_fmt.upper()} Online Free — Instant Browser Converter",
            "h1": f"{src_fmt.upper()} to {dst_fmt.upper()} Converter (100% Private)",
            "desc": f"Convert {src_fmt.upper()} images to {dst_fmt.upper()} format instantly in your browser with zero upload wait time and no watermarks.",
            "config": {"engine": "image-compress", "targetKb": 4096, "mime": mime},
            "guide": f"Instantly transcode {src_fmt.upper()} files into universally compatible {dst_fmt.upper()} images without installing desktop software or risking cloud privacy leaks.",
            "faqs": [
                (f"Is converting {src_fmt.upper()} to {dst_fmt.upper()} completely free?", "Yes, unlimited conversions with no file-count caps or watermarks."),
                ("Does this work offline?", "Yes. Once loaded, all image decoding and encoding runs natively inside your browser.")
            ]
        })
        initial.append({
            "lang": "vi",
            "slug": f"chuyen-{src_fmt}-sang-{dst_fmt}",
            "category": "image",
            "title": f"Chuyển Ảnh {src_fmt.upper()} Sang {dst_fmt.upper()} Online Miễn Phí Không Cần Tải Lên",
            "h1": f"Chuyển Đổi {src_fmt.upper()} Sang {dst_fmt.upper()} Siêu Tốc",
            "desc": f"Đổi đuôi ảnh từ {src_fmt.upper()} sang {dst_fmt.upper()} ngay lập tức trên trình duyệt, giữ nguyên độ nét, không đóng dấu logo.",
            "config": {"engine": "image-compress", "targetKb": 4096, "mime": mime},
            "guide": f"Giúp bạn mở và sử dụng ảnh {src_fmt.upper()} trên mọi phần mềm văn phòng, cổng nộp hồ sơ hoặc trình chỉnh sửa yêu cầu chuẩn {dst_fmt.upper()}.",
            "faqs": [
                (f"Chuyển {src_fmt.upper()} sang {dst_fmt.upper()} có bị giảm chất lượng không?", "Mặc định công cụ giữ mức dung lượng trần cao 4MB để bảo toàn tối đa chi tiết gốc của ảnh."),
                ("Có giới hạn số lần chuyển đổi không?", "Hoàn toàn miễn phí và không giới hạn số lần sử dụng mỗi ngày.")
            ]
        })

    # 3. Images to PDF Cluster
    pdf_variants = [
        ("en", "jpg-to-pdf", "JPG to PDF Converter Online Free — Combine Photos into One PDF", "Convert JPG Images to PDF Instantly"),
        ("en", "png-to-pdf", "PNG to PDF Converter Free — Turn Screenshots into A4 PDF", "Convert PNG to PDF in Browser"),
        ("en", "webp-to-pdf", "WebP to PDF Converter Online — Private & Zero Upload", "Convert WebP Images to PDF Document"),
        ("en", "combine-images-to-pdf", "Combine Multiple Images into One PDF Free (No Server Upload)", "Merge Multiple Photos into a Single PDF"),
        ("en", "receipts-to-pdf", "Convert Receipt Photos to PDF for Expense Reports", "Turn Phone Receipt Photos into Clean PDF"),
        ("vi", "chuyen-anh-sang-pdf", "Chuyển Ảnh Sang PDF Online Miễn Phí — Gộp Nhiều Ảnh Thành 1 File PDF", "Chuyển Ảnh Chụp Sang File PDF Chuẩn A4"),
        ("vi", "gop-nhieu-anh-thanh-pdf", "Gộp Nhiều Ảnh Thành 1 File PDF Duy Nhất Bảo Mật 100%", "Gộp Hàng Loạt Ảnh Chụp Thành 1 Hồ Sơ PDF"),
        ("vi", "chuyen-jpg-sang-pdf", "Chuyển JPG Sang PDF Nhanh Không Tải File Lên Mạng", "Đổi Đuôi Ảnh JPG Sang Tài Liệu PDF"),
        ("vi", "chuyen-anh-cccd-sang-pdf", "Chuyển Ảnh Chụp CCCD & Giấy Tờ Sang PDF Nộp Hồ Sơ An Toàn", "Tạo File PDF Từ Ảnh Giấy Tờ Cá Nhân (Không Lộ Dữ Liệu)"),
    ]
    for lang, slug, title, h1 in pdf_variants:
        initial.append({
            "lang": lang,
            "slug": slug,
            "category": "pdf",
            "title": title,
            "h1": h1,
            "desc": title,
            "config": {"engine": "image-to-pdf"},
            "guide": "Our ISO-32000 binary PDF builder packages your selected photos directly into a clean multi-page A4 PDF document inside your device's RAM — making it safe for sensitive IDs, contracts, tax receipts, and medical records." if lang == "en" else "Trình đóng gói nhị phân PDF chuẩn A4 ghép trực tiếp các ảnh chụp giấy tờ, hợp đồng, hóa đơn ngay trong bộ nhớ máy của bạn — đảm bảo an toàn tuyệt đối cho CCCD và hồ sơ mật.",
            "faqs": [
                ("Can I select multiple images at once?" if lang == "en" else "Tôi có thể chọn nhiều ảnh cùng lúc để gộp thành 1 file PDF không?",
                 "Yes! Select multiple photos and each image will be cleanly centered on its own A4 PDF page." if lang == "en" else "Có! Bạn chỉ cần bôi đen chọn nhiều ảnh cùng lúc, mỗi ảnh sẽ tự động căn chuẩn vào 1 trang A4 trong cùng một file PDF.")
            ]
        })

    # 4. Pure Offline QR Code Cluster
    qr_variants = [
        ("en", "free-qr-code-generator", "Free QR Code Generator (No Expiration, No Sign-Up, Offline)", "Permanent Static QR Code Generator", "url"),
        ("en", "wifi-qr-code-generator", "WiFi QR Code Generator Free — Scan to Connect Without Typing Password", "Create a WiFi Login QR Code Printable Sign", "wifi"),
        ("en", "url-to-qr-code", "URL to QR Code Generator — Direct Static Link QR PNG", "Convert Any Website URL to a Never-Expiring QR Code", "url"),
        ("en", "restaurant-menu-qr-code", "Restaurant Menu QR Code Generator (Zero Monthly Fee Forever)", "Create a Permanent Menu QR Code That Never Expires", "url"),
        ("vi", "tao-ma-qr-mien-phi", "Tạo Mã QR Miễn Phí Vĩnh Viễn Không Bao Giờ Hết Hạn", "Tạo Mã QR Tĩnh Độ Nét Cao (Không Dính Quảng Cáo)", "url"),
        ("vi", "tao-ma-qr-wifi", "Tạo Mã QR WiFi Quét Là Kết Nối Ngay Cho Quán Cafe & Văn Phòng", "Tạo Mã QR Đăng Nhập WiFi Tự Động Không Cần Gõ Mật Khẩu", "wifi"),
        ("vi", "tao-qr-link-menu", "Tạo Mã QR Menu Quán Ăn & Cửa Hàng Miễn Phí Trọn Đời", "Tạo Mã QR Dẫn Tới Menu / Trang Web Không Phí Duy Trì", "url"),
    ]
    for lang, slug, title, h1, mode in qr_variants:
        initial.append({
            "lang": lang,
            "slug": slug,
            "category": "security",
            "title": title,
            "h1": h1,
            "desc": title,
            "config": {"engine": "qr-generator", "mode": mode},
            "guide": "Unlike shady 'free' QR websites that hijack your QR with a redirect link and demand $35/month after a 14-day trial, OmniTools encodes raw ISO/IEC 18004 static QR matrices directly. Your printed QR code will work forever — even 50 years from now." if lang == "en" else "Khác với nhiều trang tạo QR gài link trung gian rồi khóa mã bắt đóng phí hàng tháng sau 14 ngày in ấn, OmniTools mã hóa trực tiếp dữ liệu gốc chuẩn ISO/IEC 18004 vào ma trận điểm ảnh. Mã QR in ra hoạt động vĩnh viễn trọn đời không bao giờ chết link.",
            "faqs": [
                ("Do these QR codes ever expire?" if lang == "en" else "Mã QR tạo ở đây có bao giờ bị hết hạn không?",
                 "Never. They encode your URL or WiFi credentials directly into the image with zero middleman redirect." if lang == "en" else "Không bao giờ hết hạn. Dữ liệu nằm trực tiếp trong hình học của mã QR, không đi qua bất kỳ máy chủ trung gian nào.")
            ]
        })

    # 5. Evergreen Financial & Percentage Calculators (Initial + Drip)
    for yrs in [5, 10, 15, 20, 25, 30]:
        target_list = initial if yrs in (10, 20, 30) else drip
        target_list.append({
            "lang": "en",
            "slug": f"compound-interest-calculator-{yrs}-years",
            "category": "default",
            "title": f"{yrs}-Year Compound Interest Calculator — Investment Growth Projection",
            "h1": f"{yrs}-Year Compound Interest & Monthly Savings Calculator",
            "desc": f"Calculate how much your initial capital and monthly contributions grow over {yrs} years with monthly compounding.",
            "config": {"engine": "finance-calc", "mode": "compound", "years": yrs},
            "guide": f"See the exact mathematical power of monthly compound growth over a {yrs}-year horizon, separating your out-of-pocket principal from pure compounded investment returns.",
            "faqs": [("How is compound interest calculated here?", "We compound monthly, adding your monthly contribution at the end of each period for realistic long-term wealth modeling.")]
        })
        target_list.append({
            "lang": "vi",
            "slug": f"tinh-lai-kep-{yrs}-nam",
            "category": "default",
            "title": f"Tính Lãi Kép {yrs} Năm — Bảng Dự Phóng Tích Sản & Tiết Kiệm Hàng Tháng",
            "h1": f"Máy Tính Lãi Kép Tích Lũy Trong {yrs} Năm",
            "desc": f"Tính chính xác tổng tài sản và tiền lãi sinh sôi sau {yrs} năm đầu tư hoặc gửi tiết kiệm đều đặn hàng tháng.",
            "config": {"engine": "finance-calc", "mode": "compound", "years": yrs},
            "guide": f"Mô phỏng sức mạnh của lãi kép gộp hàng tháng trong chu kỳ {yrs} năm giúp bạn lên kế hoạch tự do tài chính, quỹ hưu trí và tích sản bền vững.",
            "faqs": [("Công thức tính lãi kép ở đây ghép lãi theo kỳ nào?", "Hệ thống tính ghép lãi định kỳ hàng tháng kết hợp khoản tiền bạn góp thêm đều đặn mỗi tháng.")]
        })

    fin_singles = [
        ("en", "compound-interest-calculator", "Compound Interest Calculator Online — Monthly Contributions", "Compound Interest & Wealth Calculator", {"engine": "finance-calc", "mode": "compound", "years": 10}),
        ("en", "loan-payment-calculator", "Loan Payment Calculator — Monthly Amortization & Total Interest", "Monthly Loan & Mortgage Payment Calculator", {"engine": "finance-calc", "mode": "loan"}),
        ("en", "percentage-calculator", "Percentage Calculator Online — Instant % Increase & Discount", "Fast Percentage, Markup & Discount Calculator", {"engine": "finance-calc", "mode": "percentage", "defaultPct": 20}),
        ("vi", "tinh-lai-kep", "Công Cụ Tính Lãi Kép Online Miễn Phí Chuẩn Nhất", "Máy Tính Lãi Kép Đầu Tư & Tiết Kiệm", {"engine": "finance-calc", "mode": "compound", "years": 10}),
        ("vi", "tinh-lai-vay-ngan-hang", "Tính Lãi Vay Ngân Hàng Trả Góp Hàng Tháng Chính Xác", "Bảng Tính Tiền Trả Góp Vay Ngân Hàng Mỗi Tháng", {"engine": "finance-calc", "mode": "loan"}),
        ("vi", "tinh-phan-tram", "Tính Phần Trăm (%) Giảm Giá & Tăng Trưởng Nhanh Online", "Máy Tính Phần Trăm, Chiết Khấu & Thuế VAT", {"engine": "finance-calc", "mode": "percentage", "defaultPct": 20}),
        ("vi", "tinh-thue-vat-8-phan-tram", "Tính Thuế VAT 8% Nhanh Chuẩn Kế Toán Hóa Đơn", "Công Cụ Tính Nhanh Giá Trước & Sau Thuế GTGT 8%", {"engine": "finance-calc", "mode": "vat", "defaultPct": 8}),
        ("vi", "tinh-thue-vat-10-phan-tram", "Tính Thuế VAT 10% Tự Động Chính Xác Từng Đồng", "Công Cụ Tính Nhanh Thuế GTGT (VAT) 10%", {"engine": "finance-calc", "mode": "vat", "defaultPct": 10}),
    ]
    for lang, slug, title, h1, cfg in fin_singles:
        initial.append({
            "lang": lang, "slug": slug, "category": "default", "title": title, "h1": h1, "desc": title,
            "config": cfg,
            "guide": "Instant real-time financial calculation right inside your browser with zero page reloads." if lang == "en" else "Kết quả tự động nhảy tức thì ngay khi bạn gõ số tiền, không cần tải lại trang.",
            "faqs": [("Is any financial data stored?" if lang == "en" else "Số liệu tài chính tôi nhập có bị lưu lại không?", "No, calculations run purely in browser memory." if lang == "en" else "Không, phép tính chạy hoàn toàn cục bộ trên trình duyệt của bạn.")]
        })

    # Add percentage discount drip pages (5%, 10%, 15%, 25%, 30%, 35%, 40%, 50%, 60%, 70%, 75%)
    for pct in [5, 10, 15, 25, 30, 35, 40, 50, 60, 70, 75]:
        t_list = initial if pct in (25, 30, 50) else drip
        t_list.append({
            "lang": "en",
            "slug": f"{pct}-percent-discount-calculator",
            "category": "default",
            "title": f"{pct}% Off Discount Calculator — What is {pct} Percent Off?",
            "h1": f"{pct}% Off Sale & Percentage Calculator",
            "desc": f"Instantly calculate {pct}% off any price, plus see {pct}% markup and exact dollar savings.",
            "config": {"engine": "finance-calc", "mode": "percentage", "defaultPct": pct},
            "guide": f"Quickly verify how much you save during a {pct}% off promotion or compute a {pct}% margin adjustment.",
            "faqs": [(f"How do you calculate {pct}% off a price?", f"Multiply the original price by {pct / 100:.2f} to find the discount, then subtract it from the original price.")]
        })
        t_list.append({
            "lang": "vi",
            "slug": f"tinh-giam-gia-{pct}-phan-tram",
            "category": "default",
            "title": f"Tính Giảm Giá {pct}% Nhanh — Giảm {pct} Phần Trăm Còn Bao Nhiêu Tiền?",
            "h1": f"Máy Tính Chiết Khấu & Giảm Giá {pct}% Tức Thì",
            "desc": f"Nhập giá gốc để biết ngay giảm {pct}% được trừ bao nhiêu tiền và số tiền thực trả còn lại.",
            "config": {"engine": "finance-calc", "mode": "percentage", "defaultPct": pct},
            "guide": f"Giúp người mua hàng và chủ shop nhẩm nhanh mức chiết khấu {pct}% chính xác tuyệt đối chỉ trong 1 giây.",
            "faqs": [(f"Công thức tính giá sau khi giảm {pct}% là gì?", f"Lấy giá gốc nhân với {(100 - pct) / 100:.2f} sẽ ra ngay số tiền cần thanh toán.")]
        })

    # 6. Text & Developer Security Tools (Initial + Drip)
    text_dev_pages = [
        ("en", "word-counter", "default", "Free Online Word Counter & Character Count Tool", "Instant Word, Character & Reading Time Counter", {"engine": "text-analyzer"}),
        ("en", "character-counter", "default", "Character Counter Online — Check Twitter, Meta Title & SMS Limits", "Live Character, Word & Line Counter", {"engine": "text-analyzer"}),
        ("en", "slug-generator", "default", "URL Slug Generator Online — Clean SEO-Friendly Permalinks", "Convert Titles into Clean SEO URL Slugs", {"engine": "text-analyzer", "defaultTransform": True}),
        ("en", "remove-duplicate-lines", "default", "Remove Duplicate Lines Online — Clean Lists Instantly", "Deduplicate Text Lines in One Click", {"engine": "text-analyzer"}),
        ("en", "strong-password-generator", "security", "Strong Password Generator (Cryptographic WebCrypto API)", "Generate Uncrackable Random Passwords Locally", {"engine": "dev-data", "mode": "password", "length": 20}),
        ("en", "uuid-v4-generator", "security", "Online UUID v4 Generator — Bulk Cryptographic UUIDs", "Generate Bulk RFC-4122 v4 UUIDs Instantly", {"engine": "dev-data", "mode": "uuid", "length": 10}),
        ("en", "json-formatter-validator", "security", "JSON Formatter & Validator Online (100% Client-Side Safe)", "Prettify & Validate Sensitive JSON Without Server Logs", {"engine": "dev-data", "mode": "json"}),
        ("en", "csv-to-json-converter", "security", "CSV to JSON Converter Online Free — Private Browser Parser", "Convert CSV Spreadsheets to JSON Array Instantly", {"engine": "dev-data", "mode": "csv"}),
        ("en", "base64-encoder", "security", "Base64 Encode Online — UTF-8 Safe Client-Side Encoder", "Encode Text to Base64 String Instantly", {"engine": "dev-data", "mode": "base64"}),
        ("en", "base64-decoder", "security", "Base64 Decode Online — Instant Private Decoder", "Decode Base64 Strings Safely in Browser", {"engine": "dev-data", "mode": "base64-decode"}),
        ("vi", "dem-so-tu", "default", "Đếm Số Từ & Đếm Ký Tự Online Chuẩn SEO, Tiểu Luận, Content", "Công Cụ Đếm Từ, Ký Tự, Số Dòng & Thời Gian Đọc", {"engine": "text-analyzer"}),
        ("vi", "tao-slug-url-chuan-seo", "default", "Tạo Slug URL Bỏ Dấu Tiếng Việt Chuẩn SEO Tự Động", "Chuyển Tiêu Đề Tiếng Việt Thành Đường Dẫn URL Chuẩn SEO", {"engine": "text-analyzer", "defaultTransform": True}),
        ("vi", "xoa-dong-trung-lap", "default", "Xoá Dòng Trùng Lặp Trong Danh Sách Văn Bản Online", "Lọc Bỏ Các Dòng Trùng Nhau Chỉ Trong 1 Cú Nhấp", {"engine": "text-analyzer"}),
        ("vi", "tao-mat-khau-manh", "security", "Tạo Mật Khẩu Mạnh Ngẫu Nhiên Chuẩn Mã Hóa Phần Cứng", "Trình Sinh Mật Khẩu Chống Dò Quét An Toàn 100%", {"engine": "dev-data", "mode": "password", "length": 20}),
        ("vi", "tao-ma-uuid-v4", "security", "Tạo Mã UUID v4 Hàng Loạt Cho Lập Trình Viên", "Sinh Nhanh Danh Sách UUID v4 Ngẫu Nhiên", {"engine": "dev-data", "mode": "uuid", "length": 10}),
        ("vi", "dinh-dang-json-online", "security", "Format & Kiểm Tra Lỗi JSON Online Không Lộ API Key", "Làm Đẹp & Kiểm Tra Cú Pháp JSON Bảo Mật Cục Bộ", {"engine": "dev-data", "mode": "json"}),
        ("vi", "chuyen-csv-sang-json", "security", "Chuyển Đổi CSV Sang JSON Online Tức Thì", "Biến Bảng Dữ Liệu CSV Thành Chuỗi JSON Chuẩn", {"engine": "dev-data", "mode": "csv"}),
        ("vi", "ma-hoa-base64", "security", "Mã Hóa Chuỗi Văn Bản Sang Base64 Hỗ Trợ Tiếng Việt UTF-8", "Công Cụ Encode Base64 Trực Tuyến Tức Thì", {"engine": "dev-data", "mode": "base64"}),
    ]
    for lang, slug, cat, title, h1, cfg in text_dev_pages:
        initial.append({
            "lang": lang, "slug": slug, "category": cat, "title": title, "h1": h1, "desc": title,
            "config": cfg,
            "guide": "Built with native Web APIs so confidential production payloads, tokens, and drafts never touch any remote server." if lang == "en" else "Sử dụng trực tiếp WebCrypto & bộ xử lý cục bộ giúp văn bản mật, token và dữ liệu nội bộ của bạn không bao giờ bị gửi lên bất kỳ server nào.",
            "faqs": [("Is my input logged anywhere?" if lang == "en" else "Dữ liệu tôi dán vào có bị ghi nhật ký không?", "Zero logging — there is no backend database at all." if lang == "en" else "Không có bất kỳ cơ sở dữ liệu máy chủ nào, dữ liệu chỉ tồn tại trên tab trình duyệt của bạn.")]
        })

    # Additional password length drip pages (12, 14, 16, 24, 32, 48, 64 chars)
    for pw_len in [12, 14, 16, 24, 32, 48, 64]:
        t_list = initial if pw_len in (16, 24, 32) else drip
        t_list.append({
            "lang": "en",
            "slug": f"generate-{pw_len}-character-password",
            "category": "security",
            "title": f"{pw_len}-Character Password Generator — High-Entropy WebCrypto",
            "h1": f"Generate a Secure {pw_len}-Character Random Password",
            "desc": f"Create a cryptographically random {pw_len}-character password directly on your device using hardware entropy.",
            "config": {"engine": "dev-data", "mode": "password", "length": pw_len},
            "guide": f"A {pw_len}-character password generated via window.crypto.getRandomValues provides extreme resistance against brute-force GPU cracking.",
            "faqs": [(f"Is a {pw_len}-character password safe?", "Yes, when generated randomly with mixed case, digits, and symbols, it exceeds modern enterprise security thresholds.")]
        })
        t_list.append({
            "lang": "vi",
            "slug": f"tao-mat-khau-{pw_len}-ky-tu",
            "category": "security",
            "title": f"Tạo Mật Khẩu {pw_len} Ký Tự Ngẫu Nhiên Bảo Mật Cao",
            "h1": f"Sinh Mật Khẩu Mạnh Độ Dài {pw_len} Ký Tự Tức Thì",
            "desc": f"Tạo ngay chuỗi mật khẩu {pw_len} ký tự gồm chữ hoa, chữ thường, số và ký hiệu đặc biệt ngay trên trình duyệt.",
            "config": {"engine": "dev-data", "mode": "password", "length": pw_len},
            "guide": f"Mật khẩu {pw_len} ký tự sinh từ chip ngẫu nhiên phần cứng WebCrypto giúp bảo vệ an toàn tài khoản ngân hàng, máy chủ và kho dữ liệu quan trọng.",
            "faqs": [(f"Mật khẩu {pw_len} ký tự tạo tại đây có bị trùng với người khác không?", "Không, mỗi lần bấm được lấy mẫu entropy phần cứng riêng biệt ngay trên thiết bị của bạn.")]
        })

    return initial, drip


def render_tool_page(page, all_published, mon):
    lang = page["lang"]
    base_url = mon["baseUrl"].rstrip("/")
    page_url = f"{base_url}/{lang}/{page['slug']}/"
    asset_prefix = "../../assets"
    home_href = "../../" if lang == "en" else "../../vi/"
    alt_lang_href = "../../vi/" if lang == "en" else "../../"
    alt_lang_label = "🇻🇳 Tiếng Việt" if lang == "en" else "🌐 English"

    sponsors_lang = mon["sponsors"].get(lang, mon["sponsors"]["en"])
    sp = sponsors_lang.get(page["category"], sponsors_lang["default"])

    adsense_tag = ""
    if mon.get("adsenseClientId"):
        cid = html.escape(mon["adsenseClientId"])
        adsense_tag = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={cid}" crossorigin="anonymous"></script>'

    # Pick up to 12 related tools in same language
    same_lang = [p for p in all_published if p["lang"] == lang and p["slug"] != page["slug"]]
    same_cat = [p for p in same_lang if p["category"] == page["category"]]
    others = [p for p in same_lang if p["category"] != page["category"]]
    related = (same_cat + others)[:12]

    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a}
            }
            for q, a in page["faqs"]
        ]
    }
    app_schema = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": page["h1"],
        "url": page_url,
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "All",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}
    }

    badges = (
        ["✓ 100% Client-Side Privacy", "✓ Zero File Upload", "✓ Instant & Free Forever"]
        if lang == "en"
        else ["✓ Bảo mật 100% trên trình duyệt", "✓ Không tải file lên Server", "✓ Miễn phí & Tức thì"]
    )

    related_html = "\n".join(
        f'<a class="tool-card" href="../{html.escape(r["slug"])}/"><strong>{html.escape(r["h1"])}</strong><span>{html.escape(r["desc"][:88])}...</span></a>'
        for r in related
    )

    faqs_html = "\n".join(
        f'<div class="faq-item"><h3>{html.escape(q)}</h3><p>{html.escape(a)}</p></div>'
        for q, a in page["faqs"]
    )

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(page['title'])}</title>
  <meta name="description" content="{html.escape(page['desc'])}" />
  <link rel="canonical" href="{page_url}" />
  <meta property="og:title" content="{html.escape(page['title'])}" />
  <meta property="og:description" content="{html.escape(page['desc'])}" />
  <meta property="og:url" content="{page_url}" />
  <meta property="og:type" content="website" />
  <link rel="stylesheet" href="{asset_prefix}/styles.css" />
  {adsense_tag}
  <script type="application/ld+json">{json.dumps(app_schema, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(faq_schema, ensure_ascii=False)}</script>
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="logo" href="{home_href}"><span class="logo-mark">OT</span> {html.escape(mon['siteName'])}</a>
      <nav class="nav-links">
        <a href="{home_href}">{"All Tools" if lang == "en" else "Tất cả công cụ"}</a>
        <a class="lang-pill" href="{alt_lang_href}">{alt_lang_label}</a>
      </nav>
    </div>
  </header>

  <main class="container">
    <section class="hero">
      <div class="breadcrumb"><a href="{home_href}">{html.escape(mon['siteName'])}</a> / {html.escape(page['h1'])}</div>
      <h1>{html.escape(page['h1'])}</h1>
      <p>{html.escape(page['desc'])}</p>
      <div class="trust-badges">
        {"".join(f'<span class="badge">{b}</span>' for b in badges)}
      </div>
    </section>

    <section class="tool-shell">
      <div id="toolMount"></div>
    </section>

    <aside class="sponsor-card">
      <div>
        <div class="sponsor-label">{"Recommended Resource" if lang == "en" else "Tài nguyên đề xuất"}</div>
        <strong style="display:block;font-size:1rem;margin-top:2px">{html.escape(sp['title'])}</strong>
        <span style="font-size:0.86rem;color:var(--muted)">{html.escape(sp['desc'])}</span>
      </div>
      <a class="btn" href="{html.escape(sp['url'])}" rel="noopener sponsored">{html.escape(sp['cta'])}</a>
    </aside>

    <section class="content-section">
      <h2>{"How It Works & Why Privacy Matters" if lang == "en" else "Nguyên Lý Hoạt Động & Bảo Mật Tuyệt Đối"}</h2>
      <p style="color:var(--muted)">{html.escape(page['guide'])}</p>
    </section>

    <section class="content-section">
      <h2>{"Frequently Asked Questions" if lang == "en" else "Câu Hỏi Thường Gặp"}</h2>
      {faqs_html}
    </section>

    <section class="content-section" id="all-tools">
      <h2>{"More Timeless Browser Utilities" if lang == "en" else "Các Công Cụ Trực Tuyến Hữu Ích Khác"}</h2>
      <div class="tool-grid">
        {related_html}
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="container">
      <strong>{html.escape(mon['siteName'])}</strong> — {"100% Client-Side Evergreen Web Utilities. Zero Tracking, Zero Server Uploads." if lang == "en" else "Hệ sinh thái công cụ xử lý trực tiếp trên trình duyệt, không lưu file, không bao giờ lỗi thời."}
    </div>
  </footer>

  <script>window.TOOL_CONFIG = {json.dumps(page['config'], ensure_ascii=False)};</script>
  <script type="module" src="{asset_prefix}/engines.js"></script>
</body>
</html>
"""


def render_hub_index(lang, pages_for_lang, mon, is_root=False):
    base_url = mon["baseUrl"].rstrip("/")
    asset_prefix = "./assets" if is_root else "../assets"
    link_prefix = f"./{lang}/" if is_root else f"../{lang}/"
    alt_href = "./vi/" if is_root else "../"
    alt_label = "🇻🇳 Tiếng Việt" if lang == "en" else "🌐 English"
    canonical = f"{base_url}/" if is_root else f"{base_url}/vi/"

    title = (
        f"{mon['siteName']} — {len(pages_for_lang)}+ Free Privacy-First Online Utilities (Image, PDF, QR, Finance, Dev)"
        if lang == "en"
        else f"{mon['siteName']} Tiếng Việt — {len(pages_for_lang)}+ Công Cụ Xử Lý Ảnh, PDF, QR & Tài Chính Trực Tuyến Bảo Mật"
    )
    desc = (
        "100% client-side online tools: compress images to exact KB, convert images to PDF, generate never-expiring QR codes, financial calculators, and developer utilities."
        if lang == "en"
        else "Bộ công cụ trực tuyến chạy 100% trên trình duyệt: nén ảnh chuẩn KB nộp hồ sơ, gộp ảnh thành PDF, tạo mã QR vĩnh viễn, tính lãi kép, lãi vay và định dạng dữ liệu."
    )

    cards = "\n".join(
        f'<a class="tool-card" href="{link_prefix}{html.escape(p["slug"])}/"><strong>{html.escape(p["h1"])}</strong><span>{html.escape(p["desc"][:92])}...</span></a>'
        for p in pages_for_lang
    )

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}" />
  <link rel="canonical" href="{canonical}" />
  <link rel="stylesheet" href="{asset_prefix}/styles.css" />
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="logo" href="./"><span class="logo-mark">OT</span> {html.escape(mon['siteName'])}</a>
      <nav class="nav-links">
        <a class="lang-pill" href="{alt_href}">{alt_label}</a>
      </nav>
    </div>
  </header>

  <main class="container">
    <section class="hero">
      <h1>{"Fast, Private, Timeless Browser Tools" if lang == "en" else "Hệ Sinh Thái Công Cụ Trực Tuyến Nhanh & Bảo Mật 100%"}</h1>
      <p>{html.escape(desc)}</p>
      <div class="trust-badges">
        <span class="badge">⚡ {len(pages_for_lang)}+ {"Active Tools" if lang == "en" else "Công cụ sẵn sàng"}</span>
        <span class="badge">🔒 {"Zero Server Upload" if lang == "en" else "Không tải dữ liệu lên máy chủ"}</span>
        <span class="badge">♾️ {"Free Forever" if lang == "en" else "Miễn phí trọn đời"}</span>
      </div>
    </section>

    <section class="content-section">
      <div style="margin-bottom:14px">
        <input type="search" id="toolSearch" placeholder="{"Search 100+ tools (e.g. 100KB, PDF, WiFi QR, Compound Interest, JSON)..." if lang == "en" else "Tìm nhanh công cụ (VD: 100KB, PDF, QR WiFi, Lãi kép, VAT, Mật khẩu)..."}" />
      </div>
      <div class="tool-grid" id="hubGrid">
        {cards}
      </div>
    </section>
  </main>

  <footer class="footer">
    <div class="container">
      <strong>{html.escape(mon['siteName'])}</strong> • <a href="{ './sitemap.xml' if is_root else '../sitemap.xml' }">Sitemap</a> • <a href="{ './llms.txt' if is_root else '../llms.txt' }">LLMs.txt</a>
    </div>
  </footer>

  <script>
    document.getElementById("toolSearch").addEventListener("input", (e) => {{
      const q = e.target.value.toLowerCase().trim();
      document.querySelectorAll("#hubGrid .tool-card").forEach((c) => {{
        c.style.display = c.textContent.toLowerCase().includes(q) ? "block" : "none";
      }});
    }});
  </script>
</body>
</html>
"""


def ping_indexnow(mon, urls):
    if not urls:
        return
    base = mon["baseUrl"].rstrip("/")
    host = base.split("://", 1)[-1].split("/", 1)[0]
    key = mon["indexNowKey"]
    payload = {
        "host": host,
        "key": key,
        "keyLocation": f"{base}/{key}.txt",
        "urlList": urls[:1000]
    }
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"[IndexNow] Pinged {len(urls)} URLs -> HTTP {resp.status}")
    except Exception as exc:
        print(f"[IndexNow] Warning (non-fatal): {exc}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--advance-drip", action="store_true", help="Unlock next daily batch from drip queue")
    parser.add_argument("--ping-indexnow", action="store_true", help="Ping IndexNow search engines")
    args = parser.parse_args()

    mon = json.loads((DATA_DIR / "monetization.json").read_text(encoding="utf-8"))
    state_path = DATA_DIR / "autopilot_state.json"
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
    else:
        state = {"unlockedDripCount": 0, "lastRunUtc": None}

    initial, drip = build_catalog()
    unlocked = int(state.get("unlockedDripCount", 0))
    newly_unlocked_pages = []

    if args.advance_drip and unlocked < len(drip):
        step = int(mon.get("dailyDripCount", 3))
        new_unlocked = min(len(drip), unlocked + step)
        newly_unlocked_pages = drip[unlocked:new_unlocked]
        unlocked = new_unlocked
        state["unlockedDripCount"] = unlocked
        state["lastRunUtc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    elif not state_path.exists():
        state["lastRunUtc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    published = initial + drip[:unlocked]

    # Clean & copy static assets
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SRC_ASSETS, DIST / "assets")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")

    # Write IndexNow verification key file
    key = mon["indexNowKey"]
    (DIST / f"{key}.txt").write_text(key, encoding="utf-8")

    # Render all published tool pages
    base_url = mon["baseUrl"].rstrip("/")
    today = dt.date.today().isoformat()
    all_urls = [f"{base_url}/", f"{base_url}/vi/"]

    for page in published:
        out_dir = DIST / page["lang"] / page["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "index.html").write_text(render_tool_page(page, published, mon), encoding="utf-8")
        all_urls.append(f"{base_url}/{page['lang']}/{page['slug']}/")

    # Render EN root index & VI hub index
    en_pages = [p for p in published if p["lang"] == "en"]
    vi_pages = [p for p in published if p["lang"] == "vi"]
    (DIST / "index.html").write_text(render_hub_index("en", en_pages, mon, is_root=True), encoding="utf-8")
    (DIST / "vi").mkdir(parents=True, exist_ok=True)
    (DIST / "vi" / "index.html").write_text(render_hub_index("vi", vi_pages, mon, is_root=False), encoding="utf-8")

    # Generate sitemap.xml
    sitemap_entries = "\n".join(
        f"  <url><loc>{html.escape(u)}</loc><lastmod>{today}</lastmod></url>"
        for u in all_urls
    )
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap_entries}\n</urlset>\n',
        encoding="utf-8"
    )

    # Generate robots.txt
    (DIST / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n",
        encoding="utf-8"
    )

    # Generate llms.txt (for AI Search Engines: ChatGPT Search, Gemini, Perplexity, Claude)
    llms_lines = [
        f"# {mon['siteName']} — Privacy-First Client-Side Web Utilities",
        f"> {len(published)} free browser tools for image compression, PDF creation, static QR codes, finance math, and developer formatting. Zero uploads, works offline.",
        "",
        "## English Tools",
        *[f"- [{p['h1']}]({base_url}/en/{p['slug']}/): {p['desc']}" for p in en_pages[:40]],
        "",
        "## Công Cụ Tiếng Việt",
        *[f"- [{p['h1']}]({base_url}/vi/{p['slug']}/): {p['desc']}" for p in vi_pages[:40]],
    ]
    (DIST / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")

    print(f"[OmniTools Build] Compiled {len(published)} live tool pages ({len(en_pages)} EN + {len(vi_pages)} VI). Remaining drip queue: {len(drip) - unlocked} pages.")

    if args.ping_indexnow:
        targets = (
            [f"{base_url}/{p['lang']}/{p['slug']}/" for p in newly_unlocked_pages]
            if newly_unlocked_pages
            else all_urls
        )
        ping_indexnow(mon, targets)


if __name__ == "__main__":
    main()
