# Tiết chế, không trang trí, làm nên vẻ sang

Những trang web nhà hàng chay và khách sạn đẹp nhất mà nhóm đã đo trực tiếp (Ưu Đàm Chay, Daigo, Joia, Azerai, Xavier Pellicer) không dựa vào hoa văn hay hiệu ứng để trông sang. Cái sang ở đây đo được và đến từ sự kiềm chế. Chữ chỉ có một họ serif, đôi khi kèm một sans trầm, và rất ít cỡ. Nền là giấy ấm chứ không phải trắng tinh. Chữ dùng mực nâu hoặc đen ngả màu thay cho `#000`. Cả bảng màu chỉ có một màu xanh lá và đúng một nhấn kim loại. Section đệm 124–192px. Nút cao 44–56px, viền 1px, bo góc 0. Chuyển động chỉ là opacity trong 0.3–0.6s. Chất "Việt" gần như nằm trọn trong chất liệu và ảnh (sơn mài, giấy dó, lá sen, gỗ, vòm vôi), không nằm ở component. Với Timber · Mộc Bản, bài học trực tiếp là: Chùa Một Cột là "món ăn" duy nhất trên sân khấu, còn UI lùi lại thành một lớp chữ serif có dấu tiếng Việt thật cộng vài đường kẻ mảnh. Ràng buộc kỹ thuật lớn nhất là font. Nhiều serif "sang" phổ biến không khai báo subset `vietnamese`, kể cả Bodoni Moda mà Daigo đang dùng. Vì vậy bộ chữ đề xuất là Cormorant Garamond (display), EB Garamond (text) và Be Vietnam Pro (UI), thân chữ line-height 1.6–1.75. Nền tảng component đề xuất là Base UI, dùng qua bản Base UI của shadcn/ui và thay toàn bộ token. Nếu cần sẵn vạch mốc cho dòng thời gian thì thêm Slider của Ark UI. Ba giới hạn về độ tin cậy cần biết. Hầu hết trạng thái hover/focus không đo được vì CSS nằm khác origin. Không trang nào trong mẫu có style focus riêng. Chưa ai xem tận mắt xem dấu tiếng Việt hiển thị đẹp hay không trong từng font.

## Ba trang dẫn đầu chi tiền cho chất liệu, không cho giao diện

Ở Việt Nam, **Ưu Đàm Chay** (55 Nguyễn Du, Hà Nội) vượt xa các trang còn lại. Tháng 6/2025, nhà hàng vào danh sách Bib Gourmand và theo VnExpress là nhà hàng chay đầu tiên của Hà Nội có tên trong Michelin Guide ([VnExpress](https://e.vnexpress.net/photo/food-recipes/michelin-guide-names-5-new-hanoi-bib-gourmand-eateries-4896461.html)). Trang chạy theme WordPress tự viết bằng Tailwind và chỉ dùng **một font cho mọi chữ: Gowun Batang 400/700**. Font này có subset `vietnamese` thật nên dấu do chính font vẽ, không mượn font dự phòng ([uudamchay.vn](https://uudamchay.vn/home/); [Google Fonts CSS](https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&display=swap)). Trang chủ là slider ngang ba tấm cao đúng một màn hình, mỗi tấm là một chất liệu chụp tràn viền: sơn đỏ với phù điêu gỗ thếp vàng, giấy ngà với sen thuỷ mặc, tường vôi nâu có hốc vòm. Cái sang nằm ở chỉ đạo nghệ thuật chứ không ở tương tác. Đứng sau là **Du Yên** (Michelin Selected 2024) với sen màu nước và SFU Baskerville ([VnExpress](https://e.vnexpress.net/photo/food-recipes/du-yen-a-michelin-experience-redefining-vegetarian-dining-in-vietnam-4801718.html); [duyenvegetarian.com](https://duyenvegetarian.com/)), rồi **Hum Dining** với nền kem `#fef5ea` và ảnh biệt thự di sản ([hum-dining.vn](https://hum-dining.vn/)). Chay Garden giống một template bán hàng hơn: pop-up khuyến mãi bật lên trước và dùng tới năm họ chữ ([chaygarden.vn](https://chaygarden.vn/)). Tuệ Viên, Mây Lang Thang, Sen Tây Hồ, Sadhu và Cồ Đàm không có trang chính thức nào truy cập được. Phần nghiên cứu này vì thế chưa phủ hết giới chay cao cấp ở Việt Nam.

Ở mảng khách sạn Việt Nam, hệ chữ và component tinh nhất là của **Azerai**: Domaine Display ghép với Beausite Fit Light, nhãn in hoa giãn 0.2–0.35em, dải nền cát `#ece5dd` và nút ghost viền 1px ([azerai.com](https://azerai.com/)). Mang chất Đông Dương rõ nhất là **Hôtel des Arts Saigon**: serif The Seasons, nhấn hồng đất `#a36159`, thân chữ line-height 2.0 ([hoteldesartssaigon.com](https://www.hoteldesartssaigon.com/)). Nhóm khách sạn có một điểm chung đáng chú ý: chất Việt của họ đến gần như hoàn toàn từ nhiếp ảnh. Chữ và component đều mang tính quốc tế. Timber cũng nên dùng công thức này: component trung tính, chất Việt nằm ở cảnh 3D, chất liệu và chữ tiếng Việt.

Ở Đông Á, **Daigo** (Tokyo) là trang S+ thuần nhất. Trang không có nút, card, bo góc hay bóng đổ nào. Nền là giấy washi bằng ảnh texture, mực chữ là `#141815`. Phần lời chào đặt chữ dọc thật bằng `writing-mode: vertical-rl`, và đặt bàn chỉ qua điện thoại ([atago-daigo.jp](https://www.atago-daigo.jp/)). **King's Joy** (Bắc Kinh) kể chuyện mùa theo 24 tiết khí. Hero tháng 12 là sân tứ hợp viện phủ tuyết với chữ thư pháp dọc 「大雪」 và một con dấu đỏ ([kingsjoy.com](https://www.kingsjoy.com/)). Cần đính chính so với brief. Trang Michelin hiện ghi **Daigo một sao** chứ không phải hai, và **King's Joy hai sao** chứ không phải ba ([Michelin: Daigo](https://guide.michelin.com/en/tokyo-region/tokyo/restaurant/daigo); [Michelin: King's Joy](https://guide.michelin.com/en/beijing-municipality/beijing/restaurant/king-s-joy)). Fu He Hui không có website ([Michelin](https://guide.michelin.com/us/en/shanghai-municipality/shanghai/restaurant/fu-he-hui)). Kajitsu đã đóng cửa năm 2022 ([Wikipedia](https://en.wikipedia.org/wiki/Kajitsu)).

Ở phương Tây, **Joia** (Milan, một sao Michelin kèm sao xanh) là trang táo bạo nhất. Toàn bộ trang dùng một font, ABC Marist Book, và **mọi cấp chữ từ h1 tới h4, body, nav đến nút đều 16px/18px**. Tiêu đề chỉ khác body ở chỗ viết thường. Bù lại, section có 192px đệm trên ([joia.it](https://joia.it/it)). **Xavier Pellicer** có hệ token đầy đủ nhất: xanh rừng `#274135`, kem `#F3EDDA`, vàng `#C8A45A`, Nib Pro kết hợp Inter ([xavierpellicer.com](https://www.xavierpellicer.com/)). Eleven Madison Park đã đưa thịt và cá trở lại thực đơn từ 14/10/2025, nên nay chỉ còn là tham chiếu phụ ([CBS News](https://www.cbsnews.com/newyork/news/eleven-madison-park-ends-vegan-only-menu)). Đặt ba khu vực cạnh nhau thì thấy cùng một quy luật: trang càng sang thì càng ít component.

| Hạng | Trang | Học gì | Tránh gì |
|---|---|---|---|
| S+ | Ưu Đàm Chay | Một serif có subset `vietnamese`; chất liệu Việt chụp tràn viền; một nhấn vàng | Mô tả món 11px với line-height 1.15; `lang="en-US"` trên trang chính; màu link `#4169e1` bị rò từ theme |
| S+ | Daigo | Không có component; nền giấy; mực ngả màu; chữ dọc thật; hairline | Bodoni Moda không có tiếng Việt; weight 300 do trình duyệt tự giả |
| S+ | Joia | Một font, một màu, khoảng thở 192px, hover chỉ đổi opacity | Phân cấp chỉ bằng chữ thường thì khó áp cho tiếng Việt |
| S | Azerai, Xavier Pellicer, King's Joy | Nút ghost 1px bo 0; token màu đất; lịch tiết khí điều khiển hero | Pill bạc hà `#80FF9C`; chữ "nướng" cứng vào ảnh |
| A | Hôtel des Arts, Du Yên, Sougo | Line-height 2.0; serif display; menu đánh số | Body đen `#000` đặt cạnh Baskerville; Montserrat làm loãng không khí |

## Chữ: chỉ dùng serif có dấu tiếng Việt thật, thân chữ thoáng 1.6–1.75

Các trang mạnh chia hai cách tổ chức chữ. Cách thứ nhất là **một họ chữ, phân cấp bằng cỡ**: Ưu Đàm dùng Gowun Batang, Joia dùng ABC Marist, Plates dùng Baskerville URW ([plates-london.com](https://plates-london.com/)). Cách thứ hai là **serif cho display, sans nhẹ cho chữ thân hoặc UI**. Đây là cặp phổ biến nhất ở khách sạn: Domaine với Beausite, The Seasons với Cera Pro, Goudy với Calibre ([capellahotels.com](https://capellahotels.com/en/capella-hanoi)). Xavier Pellicer cũng theo cách này với Nib Pro và Inter. Ở Đông Á, Latin và chữ Hán được ghép qua font stack: Daigo dùng Bodoni Moda với Shippori Mincho, Sougo dùng PT Serif với A1 Mincho ([sougo.tokyo](https://sougo.tokyo/menu.html)). Phân tích ba ảnh mẫu của người dùng chỉ ra một lựa chọn rõ: **display serif tương phản cao, rất to, đi cùng chữ thân nhỏ và trầm, không có cỡ trung gian lưng chừng** ([phân tích ảnh mẫu](../local-refs/timber-redesign/01-trich-xuat-3-anh-mau.md)).

Chọn font cho Timber phải bắt đầu từ chuyện có tiếng Việt hay không, sau đó mới đến chuyện đẹp. Danh sách `subsets` trong `METADATA.pb` của repo google/fonts xác nhận có **`vietnamese`** ở các họ sau: Cormorant Garamond cùng Cormorant SC, Cormorant Upright và Cormorant Infant; Playfair Display và Playfair Display SC; Fraunces; Noto Serif Display; Prata; EB Garamond; Lora; Alegreya và Alegreya SC; Spectral; Literata; Newsreader; Be Vietnam Pro; Inter ([cormorantgaramond](https://github.com/google/fonts/blob/main/ofl/cormorantgaramond/METADATA.pb); [ebgaramond](https://github.com/google/fonts/blob/main/ofl/ebgaramond/METADATA.pb); [bevietnampro](https://github.com/google/fonts/blob/main/ofl/bevietnampro/METADATA.pb)). Ngược lại, **Bodoni Moda, DM Serif Display, Instrument Serif, Gilda Display, Marcellus, Cinzel, Italiana, Bellefair, Young Serif, Gloock và Libre Caslon đều không khai báo tiếng Việt** ([bodonimoda](https://github.com/google/fonts/blob/main/ofl/bodonimoda/METADATA.pb); [dmserifdisplay](https://github.com/google/fonts/blob/main/ofl/dmserifdisplay/METADATA.pb); [cinzel](https://github.com/google/fonts/blob/main/ofl/cinzel/METADATA.pb)). Hệ quả là không thể chép cặp Bodoni của Daigo. Nếu muốn chất Didone thì phải thay bằng Playfair Display, Prata hoặc Noto Serif Display. Be Vietnam Pro do các nhà thiết kế người Việt (Lâm Bảo, Tony Le, ViệtAnh Nguyễn) làm, có 9 weight kèm italic. Điều này vừa đúng về kỹ thuật vừa là một chi tiết hay để kể với ban giám khảo. Cần lưu ý thêm rằng font "Việt hoá" như dòng SVN- thường chỉ cho dùng cá nhân. Đã có khách hàng ở Việt Nam bị nhắc vì dùng font không giấy phép trên website và app ([BrandsVietnam](https://www.brandsvietnam.com/congdong/topic/vi-sao-viec-cap-phep-font-chu-ngay-cang-quan-trong-doi-voi-doanh-nghiep-hien-nay)). Vì thế nên ưu tiên font giấy phép OFL.

Line-height đo được trên các trang tiếng Việt chênh nhau nhiều. Ưu Đàm để body 1.15, thấp đến mức dấu chồng như Ể, Ộ, Ữ dễ chạm dòng trên. Du Yên để display 1.42 và body 1.5. Hôtel des Arts để body **2.0** (15/30), rộng nhất. Daigo và Sougo cũng dùng 2.0 cho chữ Nhật (17/34, 16/32). Hướng dẫn của Google Fonts giải thích lý do tiếng Việt cần thêm chỗ: dấu chồng (Ắ, Ẫ, Ổ) là những glyph cao nhất. Chữ hoa phải dùng bộ dấu `.case` "rộng hơn, thấp hơn, dẹt hơn" để khỏi va dòng trên. Hiện tượng dấu bị cắt đến từ WinAscent/WinDescent đặt sai ([Google Fonts Guide: Diacritics](https://googlefonts.github.io/gf-guide/diacritics.html); [Metrics](https://googlefonts.github.io/gf-guide/metrics.html)). Donny Trương khuyên đặt dấu thanh bên phải dấu mũ để chữ chảy tự nhiên. Ông lấy Palatino làm ví dụ xấu: ở font này dấu sắc đâm vào chữ *t* và dấu huyền đâm vào chữ *đ* ([Vietnamese Typography](https://vietnamesetypography.com/design-challenges/)). Chưa có nguồn có thẩm quyền nào công bố con số line-height riêng cho tiếng Việt. Các mức sau là suy luận thực hành và cần proof lại. Thân chữ tiếng Việt để **1.6–1.75**. Heading display để **≥ 1.15–1.25**, không bao giờ dùng kiểu "luxury" 0.9–1.0. Body không giãn chữ. Display chữ thường giãn tối đa từ 0 đến −0.01em. Nhãn in hoa giãn +0.06–0.12em.

Còn bốn bẫy kỹ thuật khiến chữ Việt hỏng trong khi tiếng Anh vẫn ổn. Thứ nhất, `font-synthesis-small-caps` mặc định là `auto`, nên trình duyệt có thể tự giả small caps ([MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/font-synthesis-small-caps)). Hãy đặt `font-synthesis: none` và chỉ dùng họ SC thật như Cormorant SC hay Playfair Display SC. Thứ hai, chữ ở dạng NFD (ký tự gốc cộng dấu rời) khiến dấu rơi sang font khác. Chrome có chuẩn hoá về NFC, Firefox trước đây thì không ([Mozilla bug 1337114](https://bugzilla.mozilla.org/show_bug.cgi?id=1337114); [W3C](https://www.w3.org/International/questions/qa-html-css-normalization)). Mọi nội dung nên được chạy `normalize('NFC')`. Thứ ba, khi tự host hoặc subset font phải giữ dải unicode-range tiếng Việt (U+1EA0-1EF9, U+0102-0103, U+0110-0111, U+01A0-01A1, U+01AF-01B0, U+20AB…). Thiếu dải này thì "ầ" hiện bằng font dự phòng trong khi "a" vẫn hiện bằng font thương hiệu. Thứ tư, `overflow:hidden` trên mặt nạ reveal, `background-clip:text` (đúng kiểu gradient vàng của Ưu Đàm), `line-clamp` và chiều cao cố định trên nút đều có thể cắt mất dấu chồng. Chữ thảo như Dancing Script, đang dùng ở Chay Garden, không nên dùng cho tiếng Việt. Nét chữ ký kiểu swash trong ảnh mẫu nên vẽ thành SVG hoặc chỉ dùng cho một dòng tiếng Anh.

## Bảng màu: nền giấy ấm, mực nâu, một màu xanh lá, một nhấn kim loại

Khi gộp tất cả các trang lại, bảng màu gần như tự lặp lại theo năm vai trò. **Nền giấy hoặc kem**: Hum `#fef5ea`, Azerai `#ece5dd`/`#f3eeea`, Xavier Pellicer `#F3EDDA`, TIAN `#FAF9F6`/`#F3F2EF` ([tian-restaurant.com](https://www.tian-restaurant.com/)), Daigo dùng ảnh texture washi ở khoảng `#e8e5dc` (ước). **Mực đất thay đen**: Daigo `#141815`, Du Yên `#5b2b0e`, Zannier `#4d4941` ([zannierhotels.com](https://www.zannierhotels.com/hotels/bai-san-ho/)). **Một màu xanh lá**: Ưu Đàm dùng xanh rêu lá sen `#475f38` cho drawer nav, Xavier dùng `#274135`, Joia dùng `#057953` cho toàn bộ chữ. **Một nhấn ấm**: Ưu Đàm dùng gradient vàng `#bea055 → #eed385`, Xavier dùng `#C8A45A` kèm bản đậm để làm chữ `#7A5C1C`, Hôtel des Arts dùng `#a36159`. **Sơn đỏ**: Ưu Đàm `#70232b`, Xavier `#5A1A22`, Balwoo `#7d2022`. Ảnh mẫu thứ ba, theo phân tích là mẫu gần Timber nhất, cho ra đúng bộ khung này: giấy dó ngà `#F4EEE6`, chữ nâu sô-cô-la `#402310`, panel nâu gỗ `#513521` với hoạ tiết mây in chìm cùng tông ([phân tích ảnh mẫu](../local-refs/timber-redesign/01-trich-xuat-3-anh-mau.md)).

Không nghiên cứu nào đo tương phản, nên báo cáo này tự tính theo công thức WCAG. Kết quả cho thấy vàng chỉ nên làm trang trí trên nền giấy. Chữ `#402310` trên `#F4EEE6` đạt **12.4:1**, `#70232b` đạt 9.3:1, `#475f38` đạt 6.2:1. **Vàng `#bea055` trên giấy chỉ đạt 2.2:1**, nên chỉ dùng cho hairline và ornament. Khi cần chữ vàng thì dùng `#7A5C1C` (5.4:1). Trên nền nâu `#402310`, `#bea055` lại đạt 5.7:1. Trên nền đêm `#141815`, vàng đạt 7.1:1 và màu beige của Ưu Đàm `#D7C3AD` đạt 10.5:1. Dù tương phản đủ, bản thân Ưu Đàm vẫn kém dễ đọc vì cỡ chữ quá nhỏ (11px). Một số trang tham chiếu trượt ngưỡng 4.5:1 ở chữ thân hoặc nhãn: chữ xám `#8b8b8b` của Azerai trên trắng (3.4:1), kicker `#a3a4a4` của King's Joy (2.5:1), chữ trắng trên nút `#6b9c9c` của Du Yên (3.1:1), chữ kem trên nút `#5f933a` của Hum (3.4:1). Đây là những chỗ không nên chép. Cũng nên tránh body `#000` thuần (Du Yên), xanh chói `#75d430` (Hum), san hô Resy trên EMP, hồng club `#FF0053` của Cookies Cream ([cookiescream.com](https://cookiescream.com/)), và tổ hợp đỏ vàng kiểu Tết dùng quanh năm.

## Khoảng thở, bố cục và hình ảnh: một sân khấu, một cột chữ

Khoảng trắng ở các trang này đến từ padding lớn và cột chữ hẹp, không phải từ chữ quá to. Đệm section đo được là 124px ở Daigo, 130px ở Balwoo ([balwoo.or.kr](http://eng.balwoo.or.kr/)), 192px ở Joia và 64–112px ở Xavier Pellicer. Plates giới hạn đoạn dẫn ở **767px với cỡ 24px**, tức khoảng 60–65 ký tự mỗi dòng. Joia và Xavier dùng cột khoảng 690px, Du Yên khoảng 700px. Cột 912px của King's Joy là ví dụ quá dài. Theo phân tích ảnh mẫu, chữ chiếm dưới 25% bề mặt, và khoảng 60% bề mặt là "khoảng thở có chất liệu", chẳng hạn lá sen, chứ không phải nền trơn.

Có năm mẫu bố cục lặp lại và chuyển được sang một app 3D. Mẫu thứ nhất là **header siêu mỏng, trong suốt, nằm đè lên hero tràn viền**: Joia cao 50px, có `backdrop-blur-xl` sau các link hành động; Xavier 64px; Azerai 69px; Ưu Đàm 79px. Mẫu thứ hai là **một hành động "đặt bàn" luôn hiện**, có thể là tab dính mép (Ưu Đàm), pill nổi (Hum) hay thanh đặt phòng neo đáy hero (Hôtel des Arts). Ở các nhà hàng Đông Á, hành động này lại rất kín đáo: Daigo chỉ để số điện thoại, Sougo chỉ có một link chữ dẫn sang TableCheck. Mẫu thứ ba là **menu phủ toàn màn hình thay cho panel thường trực**: drawer 500px nền `#475f38` của Ưu Đàm, overlay chữ trắng của Joia, overlay Nib Pro 24/32 với mục chưa chọn ở 70% của Xavier. Mẫu thứ tư là **danh sách đánh số như các món trong tasting menu**: Xavier đặt "01…08" ở 30% opacity cạnh tên món serif ([xavierpellicer.com/carta](https://www.xavierpellicer.com/carta)). Daigo liệt kê các bước kaiseki theo đúng thứ tự, không thêm tính từ. Mẫu thứ năm là **nhãn mùa đặt ngay trong chrome**: Joia để "Inverno 2026-27" ở giữa header. Ghép mẫu thứ tư với mẫu thứ năm sẽ ra hai thứ cho Timber. Một là danh sách điểm dừng kiểu "01 Cổng tam quan…". Hai là nhãn tiết khí hoặc âm lịch lấy từ dữ liệu. Không nên đổi stylesheet bằng tay: trang Tenryu-ji vẫn còn gắn `summer.css` vào giữa tháng 12 ([tenryuji.com](https://www.tenryuji.com/common/css/summer.css)).

Ở hình ảnh và hoạ tiết, quy luật là **một vật thể chính, một nguồn sáng**. Ưu Đàm chụp món trên nền tối với ánh sáng ấm chiếu xiên. King's Joy đặt một đĩa duy nhất, chụp thẳng từ trên xuống, trên nền đen tuyền ([kingsjoy.com/cuisine-ch](https://www.kingsjoy.com/cuisine-ch)). Ảnh mẫu dùng nắng xuyên lá loang lổ. Trong mẫu, không trang nào dùng quá một con dấu trên một màn hình. Chữ dọc thật chỉ xuất hiện ở đoạn chữ Hán ngắn. Với Timber, chữ dọc nên giới hạn ở câu đối Hán-Nôm và các nhãn kiểu biển hiệu, còn tiếng Việt và tiếng Anh vẫn đặt ngang bên cạnh. Nét hoạ tiết Lý–Trần (sen, mây, sóng, lá bồ đề) có nguồn gốc học thuật ([Người Phật Tử](https://nguoiphattu.com/tin-tuc/hoa-sen-trong-my-thuat-truyen-thong-viet.d-3477.aspx)). Giấy điệp của tranh Đông Hồ có ánh lấp lánh từ bột vỏ điệp ([Wikipedia: Đông Hồ](https://en.wikipedia.org/wiki/%C4%90%C3%B4ng_H%E1%BB%93_painting)). Cả hai nên được dùng như texture chìm có độ đậm thấp, mỗi màn hình một motif. Rồng (biểu tượng đế vương), clip-art nón lá và chữ Hán giả là những thứ làm hỏng tông khiêm nhường.

Có một chỗ hai nguồn mâu thuẫn và cần quyết định. Phân tích ảnh mẫu nói rõ "không glassmorphism". Trong khi đó Joia dùng blur nền ngay sau chữ header để chữ đọc được trên ảnh động. Cách dung hoà đề xuất là chỉ blur ở chrome nằm trên canvas 3D, với nền giấy đục từ 88% trở lên, để mắt vẫn đọc ra giấy chứ không phải kính. Đây là suy luận của báo cáo, chưa có trang nào kiểm chứng.

## Chuyển động chậm chỉ bằng opacity, tiếng Việt luôn đứng trước

Toàn bộ chuyển động đo được đều chậm và chủ yếu là opacity. Ưu Đàm dùng 0.3s `cubic-bezier(0.4,0,0.2,1)`, kèm hai hairline trượt vào từ hai bên khi hover link. Daigo cho từng section mờ dần hiện ra khi cuộn tới (`opacity 0.5s ease`). Joia hover hạ opacity xuống `.4` và dùng một đường cong riêng `cubic-bezier(.51,.19,.1,1)` cho opacity 0.2s và transform 0.6s. EMP cho nav hiện dần trong 1.5s ([elevenmadisonpark.com](https://www.elevenmadisonpark.com/)). Xavier Pellicer kẻ gạch chân bằng `scaleX` chạy từ trái sang. **Không trang nào dùng GSAP, Lenis, parallax hay thư viện chuyển trang.** Ngân sách chuyển động này rất hợp với Timber, vì camera WebGL đã là chuyển động chính, UI không nên tranh. Những thứ nên tránh là slider có mũi tên (Plates, Gauthier), lightbox khuyến mãi bật khi tải trang (Cookies Cream) và hàng logo báo chí.

Song ngữ trên các trang tham chiếu gần như luôn được tách thành URL riêng có nút chuyển. Ưu Đàm tách `/vi/trang-chu/` và `/home/`, Daigo có `index_en.html`, Tenryu-ji có `/en/ /cn/ /kr/` ([tenryuji.com/en/shigetsu](https://www.tenryuji.com/en/shigetsu/)). Có hai biến thể đáng học hơn. King's Joy và Balwoo đặt tiếng Anh thành một dòng phụ nhỏ ngay dưới tên bằng tiếng bản địa. Trang tiếng Anh của Ưu Đàm vẫn giữ nguyên "ĐẶT BÀN" và các từ tiếng Việt có dấu ("sâm đất", "Sóc Trăng"). Ảnh mẫu thực đơn "Món Súp" đẩy ý này xa hơn. Tên món tiếng Việt là serif đứng. Tên tiếng Anh nằm ngay dưới. Mô tả tiếng Anh dùng *italic*. "Soup" xoay dọc 90° cạnh tiêu đề ([phân tích ảnh mẫu](../local-refs/timber-redesign/01-trich-xuat-3-anh-mau.md)). Không tìm được nguồn nào xác nhận "VI đứng + EN nghiêng" là quy ước ngành. Đây là suy luận thiết kế, nhưng nó khớp cả với ảnh mẫu lẫn với thứ bậc ở King's Joy và Balwoo. Vì vậy Timber nên **hiện song ngữ thường trực theo thứ bậc**: tiếng Việt là chữ chính, tiếng Anh nhỏ khoảng 0.6–0.7× và nghiêng, mỗi đoạn có `lang="vi"`/`lang="en"` riêng. Nên tránh hai lỗi đã thấy là `lang="en-US"` trên trang tiếng Việt (Ưu Đàm) và thiếu hẳn thuộc tính `lang` (Daigo). In hoa giãn chữ chỉ nên dùng cho nhãn tiếng Anh ngắn. Tiếng Việt giữ kiểu viết hoa đầu câu, vì một dòng in hoa có dấu chồng sẽ cao và rối.

## Thông số component đo được hội tụ quanh nút 44–56px, viền 1px, bo 0

Ở nhóm khách sạn sang, nút chính cao **46–56px**, viền hairline 1px, **bo 0**, padding ngang 20–30px, nhãn in hoa giãn chữ. Nhà hàng thì chia hai phe: một phe dùng pill (Hum, Xavier, Cookies Cream), phe kia vuông (Plates, Ưu Đàm, nút chính của Du Yên). Bảng dưới gom mọi thông số nút đo bằng `getComputedStyle` ở viewport 1440×900. Ô ghi "—" là không đo được, phần lớn vì CSS hover nằm ở origin khác.

| Trang | Nút | Cao × rộng | Padding (T/R/B/L) | Chữ | Letter-spacing | Viền · bo · nền | Transition |
|---|---|---|---|---|---|---|---|
| Ưu Đàm | "ĐẶT BÀN" dính mép phải | 50 × 150 | 19/12/8/12 | Gowun Batang 17/19.55, in hoa | normal | không viền · 0 · ảnh texture vàng | 0.3s cubic-bezier(0.4,0,0.2,1) |
| Du Yên | "Đặt bàn" ở nav | 52 × 145 | 16/32 | Montserrat 16/20 w400 | — | không viền · 0 · `#6b9c9c` | 0.4s |
| Du Yên | Outline | 43 × 215 | 10/45/11/6 | Montserrat 20/20 | — | 1px `#5b2b0e` · **10px** · trong suốt | 0.3s |
| Hum | "Đặt bàn" nổi | 48 × 195 | 13/10/11/10 | Candara 20/24 w700 | 0.3px | không viền · **pill 50px** · `#5f933a` | 0.3s |
| Azerai | Ghost "EXPLORE" | 56 × 155 | 15/30 | Beausite Fit Light 16/24, in hoa | **3.2px (0.2em)** | 1px trắng · 0 · trong suốt | 0.1s ease-in-out |
| Azerai | "Join" | 38 × 73 | 6/20 | Domaine Display 16 | — | 1px · 0 · `#ece5dd` | 0.1s |
| Hôtel des Arts | Filled | 50 × 155 | 0/30 | Cera Pro 18 w300, in hoa | — | 1px `#a36159` · 0 · `#a36159` | 0.5s ease-in-out |
| Hôtel des Arts | Ghost | 50 × 200 | 0/20 | Cera Pro 16 w500, in hoa | 0.8px | 1px trắng · 0 | 0.3s |
| Capella Hanoi | Hollow | — | 8/10/6/10 | Calibre 12, in hoa | 0.48px | 1px `#242f3a` · 0 | 0.3s cubic-bezier(0.25,0.46,0.45,0.94) |
| Hanoia | Primary | 46 × 135 | 10/30 | Gotham 16/22 w500–700 | — | 0 · `#000` | — |
| Shigetsu | Đặt chỗ | 60 × 580 | 0/15 | 16 w700 | 1.6px (0.1em) | 0 · **6px** · `#95924d` | 0s |
| Joia | Ghost "Prenota" (overlay) | 26 × 114 | 8 | ABC Marist 16, chữ thường | — | 1px trắng · **3px** | .2s cubic-bezier(.51,.19,.1,1) |
| Plates | "Book Now" | 44 × 166 | 9/10/9/26.6 | Baskerville URW 18/24 | — | 1px trắng · 0 · trong suốt | .3s cubic-bezier(.25,.01,.04,1) |
| TIAN | `.button--light` | **70** × ≥210 | 28/56 | Myriad 14 **w900**, in hoa | — | 0 · 2px · trắng; hover `#CDC2A1` | .25s ease-out |
| EMP | "Book on Resy" | 59.4 × 342 | 0/20.2 | nobel 20.2 w700 | — | 0 · 6.4px · `#FC4837` | .1s linear |
| EMP | "Sign Up" | 64 | 22.4/32 | nobel 20.2 w300 | — | 0 · 0 · `#15325C` | — |
| Xavier Pellicer | "Reservar mesa" | 48 | 0/20 | Inter 14/20 w500 | — | 1px rgba(36,48,28,.3) · pill · `#80FF9C` | — |
| Cookies Cream | "Book A Table" | 50.4 × 253 | 14/84 | Inter 14/22.4 w700 | −0.3px | 0 · pill 55px · trắng | .3s |
| Gauthier Soho | `.sbutton` | 56 × ≥300 | 15/32 | Raleway 24/24 | — | 1px **dotted** · 0; hover `#97866B` | .2s |

Nguồn: [uudamchay.vn](https://uudamchay.vn/home/), [duyenvegetarian.com](https://duyenvegetarian.com/), [hum-dining.vn](https://hum-dining.vn/), [azerai.com](https://azerai.com/), [hoteldesartssaigon.com](https://www.hoteldesartssaigon.com/), [capellahotels.com](https://capellahotels.com/en/capella-hanoi), [hanoia.com](https://hanoia.com/), [tenryuji.com](https://www.tenryuji.com/en/shigetsu/), [joia.it](https://joia.it/it), [plates-london.com](https://plates-london.com/), [tian-restaurant.com/wien](https://www.tian-restaurant.com/wien/), [elevenmadisonpark.com](https://www.elevenmadisonpark.com/), [xavierpellicer.com](https://www.xavierpellicer.com/), [cookiescream.com](https://cookiescream.com/), [gauthiersoho.co.uk](https://www.gauthiersoho.co.uk/).

Các component còn lại ít được đo hơn nhưng vẫn cho thấy xu hướng rõ:

| Component | Thông số đo được | Ý nghĩa cho Timber |
|---|---|---|
| Link chữ | EMP: gạch chân 1px, **offset 3.2px**. Xavier: **offset 4px**, màu kem 85% opacity; gạch chân hover vẽ bằng `scaleX` 0→1. Joia: không gạch chân, có mũi tên, hover opacity .4. Ưu Đàm: hover thành chữ gradient vàng. Azerai: 15/22.5, giãn 3px, in hoa | Gạch chân 1px offset 3–4px, vẽ ra khi hover |
| Nav | Ưu Đàm: header 79px, chữ 16px, cách nhau ≈40px. Du Yên: 16/20, cách ≈60px. Capella: Calibre 14, giãn 0.8–1px, in hoa. EMP: nobel 17.68, giãn 0.02em. Daigo: tab dọc Shippori Mincho 13/31.2 chữ trắng trên `#141815`. Joia: header 50px, mục 16/18, padding 4/8 | Header 56–64px, mục 15–16px, cách 32–40px |
| Món / mục danh sách | Ưu Đàm: tên 18.72, giá 16, mô tả **11/16**, 4 cột rộng 312px. Daigo: 13/18.2, bảng rộng 394px, kẻ trên 1px `#141815`. Joia: 16/18, cách nhau 24px, cột 695px. Plates: 18/30, margin dưới 20px. Xavier: số 12/16 ở 30% + tên Nib Pro 20/28, kẻ trên 1px 10%, padding dưới 16px. Joia accordion: dòng 44px, padding 12/0, kẻ dưới 1px | Số thứ tự + tên VI serif + dòng EN nghiêng, hairline 1px, padding 16px |
| Panel / card | Daigo và Joia: không có (radius 0, không bóng). TIAN: padding 70/60, radius 2px, không bóng. King's Joy: 216×251, radius 16px, viền 1px `#dee2e6`, không bóng. Xavier banner: radius 16px. Cookies Cream: radius 88px (nên tránh) | Không bóng; radius 0; tách lớp bằng màu nền và hairline |
| Đường chia | Hôtel des Arts: **50×1** `#cfcfcf`. Azerai: ngắn ở giữa khoảng 60–80×1 (ước). King's Joy: hai hairline 151px kẹp tiêu đề. Du Yên: 71×2 trắng. Hum: 250×1 `#a9a9a9`. Daigo: 1px `#828282`. Xavier: 1px ở 10% alpha | Hairline ngắn 48–64px ở giữa, hoặc kẻ ngang toàn cột ở 12–18% mực |
| Input | Azerai: 39px, nền `#f3eeea`, không viền, Domaine 15. Hôtel des Arts: 50px, viền 1px `#d8d8d8`. EMP: 73.8px, viền 1px rgba(0,0,0,.12), padding 22.4/32. Capella: chỉ kẻ dưới, padding 12/30/6/0 | Cao 48px, nền giấy đậm hơn một bậc, kẻ dưới 1px |
| Focus | **Không trang nào trong mẫu định nghĩa `:focus` riêng.** Các hệ product: Spectrum dày 2px, cách 2px; shadcn vòng 3px ở 50%; Carbon inset 1px | Phải tự định nghĩa, xem phần token |

Thang nút của các hệ product là mốc đối chiếu. Spectrum, Carbon và Radix Themes cùng dùng **24 / 32 / 40 / 48px**. Mantine lệch ra với 30/36/42/50/60. Mặc định của shadcn là 36px với `rounded-md` ([spectrum-tokens](https://unpkg.com/@adobe/spectrum-tokens/dist/json/variables.json); [Carbon](https://carbondesignsystem.com/components/button/style/); [Radix Themes base-button.css](https://raw.githubusercontent.com/radix-ui/themes/main/packages/radix-ui-themes/src/components/_internal/base-button.css); [shadcn button.tsx](https://raw.githubusercontent.com/shadcn-ui/ui/main/apps/v4/registry/new-york-v4/ui/button.tsx)). Đặt hai nhóm cạnh nhau thì thấy nút "sang" nằm ở **đầu trên** của thang product (48–56px), dùng padding ngang khoảng gấp đôi, và bỏ hẳn bo 4–8px mà hệ product coi là mặc định. Spectrum còn quy định chiều rộng tối thiểu bằng 2.25 lần chiều cao và có thang mobile ×1.25. Đây là hai quy tắc đáng giữ cho tablet.

## Nền tảng component: Base UI qua shadcn, thêm Ark Slider cho dòng thời gian

Timber cần khoảng 14 loại component: nút, nhóm toggle chọn tốc độ, slider có vạch mốc cho dòng thời gian, panel thu gọn, dialog hoặc sheet, popover, tooltip, tabs, chip, vùng cuộn, toast, ô nhập, phím tắt kbd và thanh tiến trình. Nên dùng thư viện **headless** để không phải gỡ một visual language có sẵn. **Base UI** (`@base-ui/react`) do nhóm MUI làm, giấy phép MIT. Bản v1.0 ra ngày 11/12/2025, bản mới nhất là 1.9.0 (09/10/2026), React peer `^17 || ^18 || ^19`, gồm 35 component. Nó phủ mọi nhu cầu của Timber trừ chip và kbd, mà hai thứ này tự làm rất dễ ([base-ui.com/llms.txt](https://base-ui.com/llms.txt); [npm](https://registry.npmjs.org/@base-ui/react)). Từ tháng 7/2026, shadcn/ui tạo dự án mới với **Base UI làm mặc định**, vẫn hỗ trợ đầy đủ Radix, và cung cấp sẵn Kbd, Toast, Toggle Group, Sheet, Scroll Area, Progress dưới dạng file nguồn sửa được ([shadcn changelog](https://ui.shadcn.com/docs/changelog/2026-07-base-ui-default); [shadcn components](https://ui.shadcn.com/docs/components)). Điểm yếu duy nhất đáng kể là slider: Base UI, Radix và React Aria đều không có API vạch mốc. **Ark UI** là thư viện duy nhất có sẵn `Slider.MarkerGroup`/`Slider.Marker` ([Ark UI slider](https://ark-ui.com/docs/components/slider)).

| Lựa chọn | Giấy phép · bản mới nhất | Ưu | Nhược |
|---|---|---|---|
| **Base UI + shadcn (đề xuất)** | MIT · 1.9.0 | Đủ 12/14 nhu cầu; lớp component đi theo dòng dõi đội làm Radix; Tailwind v4 | Không có vạch mốc slider; giao diện mặc định của shadcn (36px, `rounded-md`, sans) phải ghi đè toàn bộ |
| React Aria Components | Apache-2.0 · 1.23.0 | Accessibility và i18n sâu nhất; có TagGroup làm chip; có Storybook starter cho Tailwind | Không có ScrollArea; API dài dòng hơn |
| Ark UI | MIT · 5.40.3 | Có vạch mốc slider và Segment Group | Cộng đồng nhỏ (5.5k sao); Park UI đi kèm đã cũ (preset 2024-11-22) |
| Headless UI | MIT · 2.2.10 | Gọn | Thiếu Slider, Tooltip, Toast, Toggle Group |
| Mantine / Radix Themes / HeroUI | MIT / MIT / Apache-2.0 | Khởi động nhanh | Có sẵn visual language sẽ đụng phong cách nhà hàng; Mantine 9 đòi React ^19.2.0 |

Nguồn: [react-aria.adobe.com](https://react-aria.adobe.com/llms.txt), [@ark-ui/react](https://registry.npmjs.org/@ark-ui/react), [headlessui.com](https://headlessui.com/), [Mantine Button](https://mantine.dev/core/button/), [@park-ui/panda-preset](https://registry.npmjs.org/@park-ui/panda-preset).

Radix, Base UI và Ark đều không có Storybook công khai. Trang docs có demo chạy trực tiếp chính là catalogue của chúng. Để xem giải phẫu component và các trạng thái, nên mở Storybook của Carbon (react.carbondesignsystem.com), Primer, Spectrum Web Components và **React Aria Tailwind starter**. Starter này gần stack của Timber nhất ([react-aria-tailwind-starter](https://react-aria.adobe.com/react-aria-tailwind-starter/)). Khi cần con số chính xác thì đọc file token, không đọc Storybook. File JSON của Spectrum là nguồn duy nhất quy định đủ chiều cao, padding, radius và focus cho cả desktop lẫn mobile. Hai điểm chưa được kiểm chứng: dùng Base UI và Ark trên cùng trang có xung đột focus hoặc portal hay không, và bản Base UI Slider của shadcn đã có vạch mốc chưa. Nếu muốn ít phụ thuộc, có thể tự vẽ vạch mốc theo phần trăm trên `Slider.Control` của Base UI.

## Đề xuất token khởi điểm (KHUYẾN NGHỊ, chưa proof)

> **Đây là đề xuất của báo cáo, không phải giá trị đo từ một trang nào.** Mỗi giá trị được suy ra từ các số đo ở trên và từ ảnh mẫu. Trước khi chốt cần qua ba bước: (1) proof dấu bằng chuỗi `ẪỔỰỆẮẰẲẴẶ Ầ Ở Ữ Ự — ầ ẫ ổ ự ệ ắ ẳ ẵ ơ ư đ Đ` ở 72/32/16px, line-height 1.0/1.2/1.6, dạng roman, italic và SC; (2) đo tương phản trên ảnh render thật của cảnh 3D; (3) kiểm tra nhanh bằng mắt với người dùng.

```css
/* Timber · Mộc Bản — token đề xuất (Tailwind v4 @theme). KHUYẾN NGHỊ, chưa chốt. */
@theme {
  /* Màu: giấy & mực (nguồn: ảnh mẫu 3, Ưu Đàm, Xavier Pellicer, Daigo) */
  --color-giay:      #F4EEE6;  /* nền chính, giấy dó ngà (ảnh mẫu) */
  --color-giay-2:    #ECE5DD;  /* dải nền / input (Azerai) */
  --color-muc:       #402310;  /* chữ chính, nâu sô-cô-la: 12.4:1 trên giay */
  --color-muc-nhat:  #6B5443;  /* chữ phụ, suy ra: 6.1:1 trên giay */
  --color-go:        #513521;  /* panel đảo màu, nâu gỗ (ảnh mẫu) */
  --color-sen:       #475F38;  /* xanh lá sen (Ưu Đàm): 6.2:1 */
  --color-sen-dem:   #1A2E18;  /* lá sen tối (ảnh mẫu 1) */
  --color-son:       #70232B;  /* sơn đỏ (Ưu Đàm): 9.3:1 */
  --color-chu-son:   #B5301C;  /* chu sa, con dấu, MỘT lần/màn hình (ước, ảnh mẫu) */
  --color-vang:      #BEA055;  /* vàng lá: CHỈ hairline/ornament (2.2:1 trên giay) */
  --color-vang-muc:  #7A5C1C;  /* khi cần chữ vàng trên giấy: 5.4:1 */
  --color-dem:       #141815;  /* nền đêm, mực sumi (Daigo) */
  --color-dem-chu:   #D7C3AD;  /* chữ trên nền đêm (Ưu Đàm): 10.5:1 */
  --color-ke:        rgb(64 35 16 / 0.18); /* hairline = muc ở 18% */

  /* Chữ (mọi họ đều khai báo subset vietnamese) */
  --font-display: "Cormorant Garamond", "Playfair Display", serif;
  --font-text:    "EB Garamond", serif;
  --font-ui:      "Be Vietnam Pro", system-ui, sans-serif;

  /* Thang cỡ: tương phản mạnh, bỏ các cỡ lưng chừng */
  --text-label: 0.75rem;   /* 12, nhãn EN in hoa +0.12em */
  --text-ui:    0.875rem;  /* 14, chrome UI */
  --text-small: 0.9375rem; /* 15, dòng EN nghiêng, chú thích */
  --text-body:  1.125rem;  /* 18, thân serif (EB Garamond nhỏ mắt) */
  --text-h3:    1.5rem;    /* 24, tên điểm dừng / món */
  --text-h2:    2.25rem;   /* 36 */
  --text-h1:    3.5rem;    /* 56 */
  --text-display: 5rem;    /* 80, chỉ một lần/màn hình */
  --leading-body: 1.7;     --leading-display: 1.2;  --leading-ui: 1.4;
  --tracking-caps-en: 0.12em;  --tracking-caps-vi: 0.06em;  --tracking-display: 0;

  /* Khoảng cách: bậc 4px, đầu trên rất rộng */
  --space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px; --space-6: 24px;
  --space-8: 32px; --space-12: 48px; --space-16: 64px; --space-24: 96px;
  --space-32: 128px; --space-48: 192px;
  --measure: 40rem;        /* 640px ≈ 65 ký tự */
  --header-h: 64px;

  /* Hình khối: bo 0, không bóng */
  --radius-none: 0; --radius-hair: 2px; --radius-round: 9999px; /* round CHỈ cho thumb/avatar */
  --shadow: none;

  /* Chuyển động */
  --ease-mocban: cubic-bezier(.51,.19,.1,1);   /* Joia */
  --ease-standard: cubic-bezier(0.4,0,0.2,1);  /* Ưu Đàm */
  --dur-fast: 150ms; --dur-base: 300ms; --dur-slow: 600ms; --dur-reveal: 500ms;
}
/* Bắt buộc toàn cục */
:root { font-synthesis: none; }
html[lang="vi"] body { line-height: var(--leading-body); }
```

Thông số component đề xuất dưới đây cũng là **khuyến nghị**. Cột cuối ghi số đo hoặc nguồn làm căn cứ.

| Component | Đề xuất | Căn cứ |
|---|---|---|
| Button, size | sm **36px** (chrome đè lên 3D) · md **48px** (mặc định) · lg **56px** (hero "Vào chùa"). Rộng tối thiểu = 2.25 × chiều cao | Xavier 48, Hum 48, Hôtel des Arts 50, Azerai 56; Spectrum min-width 2.25× |
| Button, padding ngang | sm 16 · md 28 · lg 36px; cạnh có icon giảm còn 2/3 | Azerai 30, Hôtel des Arts 20–30; padding pill của Spectrum + ~33% |
| Button, chữ | Nhãn tiếng Việt: EB Garamond 17–19px, w500, viết hoa đầu câu, giãn 0.02em. Nhãn tiếng Anh/chrome: Be Vietnam Pro 13–14px w500, in hoa, giãn 0.12em. `line-height: 1` kèm `padding-block` ≥ 0.2em để không cắt dấu | Ưu Đàm (serif 17px); Azerai/Hôtel des Arts (sans in hoa giãn chữ); Google Fonts Guide về dấu chồng |
| Button, biến thể | **primary**: nền `--color-muc`, chữ `--color-giay`, viền 1px cùng màu. **quiet**: trong suốt, viền 1px `--color-muc`. **ghost**: chỉ có chữ, gạch chân 1px vẽ ra bằng `scaleX`. Trên 3D: quiet với nền giấy 88% + `backdrop-blur(12px)` | Plates/Azerai (viền 1px bo 0); Xavier (scaleX); Joia (blur) |
| Button, trạng thái | hover: primary → `--color-go`, quiet → nền `--color-muc` ở 6%, 300ms `--ease-standard`. pressed: opacity .85. disabled: opacity .4 và nên tránh dùng. loading: giữ nhãn, thêm spinner 14px | Ưu Đàm 0.3s; TIAN đổi nền khi hover; GOV.UK khuyên tránh nút disabled ([GOV.UK](https://design-system.service.gov.uk/components/button/)) |
| Focus (mọi control) | `outline: 2px solid var(--color-muc); outline-offset: 2px`. Trên nền đêm hoặc 3D: vòng `--color-giay` 2px cộng viền ngoài `--color-dem` 1px để nổi trên cảnh rối | Spectrum: dày 2px, cách 2px; lo ngại vòng mờ 3px của shadcn biến mất trên nền 3D |
| Toggle group (tốc độ) | Cao 32px, mỗi mục padding 0 12px, Be Vietnam Pro 13px chữ số tabular. Khung viền 1px `--color-ke`, radius 0. Mục được chọn: nền `--color-muc`, chữ giấy, thêm một dấu hiệu không dựa vào màu (gạch chân 2px) | Base UI Toggle Group; WCAG không chỉ dựa vào màu |
| Slider dòng thời gian | Track 1px `--color-muc` 30%, phần đã chạy 2px `--color-muc`, thumb tròn 14px có vòng giấy 2px. Vạch mốc 1×8px; nhãn niên đại EB Garamond italic 14px. Mỗi lần bấm phím = một thời kỳ; `Value` hiện qua tooltip | Base UI Slider + vạch tự vẽ, hoặc Ark `Slider.Marker` |
| Link | Gạch chân 1px, `text-underline-offset: 4px`, màu mực. Hover: đậm gạch chân hoặc đổi sang `--color-son` | EMP 3.2px, Xavier 4px |
| Nav / header | Cao 64px, trong suốt trên 3D. Mục 15px, cách 32–40px. Nhãn mùa (tiết khí) ở giữa. Menu chính là overlay toàn màn hình, mục Cormorant 32px, mục chưa chọn ở 70% | Joia 50px + nhãn mùa; Xavier 64px + overlay 70%; Ưu Đàm cách ≈40px |
| Mục danh sách (điểm dừng tour) | Số "01" Be Vietnam Pro 12px tabular ở 40%. Tên VI Cormorant 24/1.25. Dòng EN: EB Garamond italic 15px `--color-muc-nhat`. Kẻ trên 1px `--color-ke`, padding 16px 0 | Xavier "01" 30% + kẻ 10%; ảnh mẫu VI đứng/EN nghiêng |
| Panel / sheet (hướng dẫn, chat) | Radius 0, không bóng. Nền giấy 92% + blur trên 3D. Padding 24/32px. Kẻ trái 1px `--color-ke`. Panel nhấn đảo màu (`--color-go` + chữ giấy) chỉ một lần mỗi màn hình | Daigo/Joia không bóng; TIAN padding 70/60; ảnh mẫu 3 panel nâu |
| Đường chia | Hairline ngắn 64×1px ở giữa, `--color-muc` 40%. Đường kẻ toàn cột 1px `--color-ke`. Ornament: một nét mây SVG in chìm cùng tông | Hôtel des Arts 50×1, Azerai ≈60–80; ảnh mẫu mây in chìm |
| Input / textarea | Cao 48px, nền `--color-giay-2`, không viền hộp, kẻ dưới 1px `--color-muc` 40%, padding 0 16px, EB Garamond 17px | Azerai (nền `#f3eeea`, không viền); Capella (chỉ kẻ dưới) |
| Tooltip / popover | Nền giấy, viền 1px `--color-ke`, radius 0, không bóng. Be Vietnam Pro 13/1.5, padding 6/10px, trễ 400ms | Suy luận từ quy tắc không bóng |
| Chip | Cao 28px, padding 0 12px, viền 1px `--color-ke`, radius 0. Dạng chọn được = Toggle | Base UI Toggle (không có Chip riêng) |
| Kbd | Be Vietnam Pro 12px, cao 20px, padding 0 6px, viền 1px, radius 2px | shadcn Kbd làm mẫu |
| Toast / progress | Toast nằm giữa đáy, nền giấy, kẻ trên 1px `--color-vang`. Progress: track 1px, phần đã chạy 2px, % bằng chữ số tabular | Vàng chỉ dùng làm hairline (tương phản 2.2:1) |
| Chuyển động | Hiện ra: opacity 500ms. Hover: 300ms. Mặt nạ reveal phải có `padding-block: 0.2em` hoặc `overflow: clip` + `overflow-clip-margin`. Có chế độ `prefers-reduced-motion` | Daigo 0.5s; Joia; bẫy cắt dấu |

## Kết luận

Thay đổi lớn nhất cho Timber không nằm ở một bảng màu mới, mà ở cách nghĩ về độ đậm của UI. Bản "Đêm rằm" hiện tại có nền chàm, các bảng nổi ở bốn góc và nút chuyển VI/EN. Các trang S+ cho thấy hướng ngược lại: bớt component, chỉ còn chữ, hairline và chất liệu, để Chùa Một Cột giữ vai "món ăn" như ảnh mẫu đã gợi ý. Cái sang nằm ở những gì bị bỏ đi: bóng đổ, bo góc trung bình, màu nhấn thứ hai, cỡ chữ lưng chừng, chuyển động có transform. Vì thế đây vừa là cách làm rẻ nhất về kỹ thuật, vừa là cách khó nhất về kỷ luật. Mỗi lần ai đó muốn thêm một card hay một hiệu ứng, hệ token ở trên phải đủ chặt để nói "không".

Với một app tiếng Việt, rủi ro thật không nằm ở thẩm mỹ mà ở dấu. Ngay trang tốt nhất của Việt Nam vẫn để line-height 1.15 và chữ 11px. Font Latin của trang S+ nhất Đông Á (Bodoni Moda ở Daigo) không có tiếng Việt. Các font riêng của Joia, Xavier Pellicer và nhóm khách sạn (ABC Marist, Nib Pro, Domaine, The Seasons) cũng chưa ai kiểm tra độ phủ tiếng Việt. Hiệu ứng "sang" phổ biến nhất, chữ hiện qua mặt nạ và chữ gradient, lại chính là thứ cắt mất dấu chồng. Bước nên làm trước mọi màn hình là một trang proof dùng chuỗi kiểm tra ở trên, chạy trên nền giấy và trên canvas 3D. Việc này rẻ, và nó sẽ quyết định Cormorant Garamond hay Playfair Display được giữ lại. Còn một lợi thế mà chưa trang nào trong mẫu khai thác: dùng âm lịch và 24 tiết khí để đổi hero, ánh sáng cảnh và nhãn mùa theo dữ liệu. Đây là cách King's Joy tạo chiều sâu văn hoá, và Timber làm được điều đó tự động thay vì đổi stylesheet bằng tay.
