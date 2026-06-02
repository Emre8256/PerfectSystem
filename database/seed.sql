-- Temiz / kurallara uygun üyeler
INSERT INTO members (uye_no, ad, soyad, email, telefon, adres, aciklama, created_at) VALUES
('UYE10001', 'Ahmet',  'Yılmaz', 'ahmet@example.com', '05321234567', 'Ankara',   'Düzenli okuyucu.',          '2025-01-01T10:00:00'),

('UYE10002', 'Ayşe',   'Demir',  'ayse@example.com',  '05439876543', 'İstanbul', 'Öğrenci üyelik.',           '2025-01-02T11:00:00'),

('UYE10003', 'Mehmet', 'Kara',   'mehmet@example.com','05001234567', 'İzmir',    'Çokça kitap ödünç alıyor.', '2025-01-03T12:00:00');



-- Kuralları bozan, Guardian testleri için üyeler
INSERT INTO members (uye_no, ad, soyad, email, telefon, adres, aciklama, created_at) VALUES

-- 1) Çok kısa üye numarası + çok kısa ad + çok kısa soyad + hatalı email + kısa telefon
-- ihlal edilen kurallar
('12',
 'A',
 'B',
 'melekgmail.com',
 '0535',
 'Bilinmiyor',
 'Test amaçlı çok hatalı kayıt.',
 '2025-01-04T13:00:00'),

-- 2) Sadece sembolden oluşan uye_no + çok kısa soyad + rakamlı soyad + bozuk telefon + XSS + SQL
-- ihlal edilen kurallar
('!!!!!!!!',
 'Ali',
 '1',
 'hack@evil.com',
 'abcd12345',
 'DROP TABLE',
 '<script>alert(1)</script>',
 '2025-01-05T14:00:00'),

-- 3) İsim alanında XSS + email alanında XSS + aşırı uzun telefon
-- ihlal edilen kurallar
('UYE99999',
 'Elif<script>',
 'Kaya',
 'test<script>@gmail.com',
 '9999999999999999',
 'Ankara',
 'Normal görünümlü ama isim ve email alanları bozuk.',
 '2025-01-06T10:30:00');
