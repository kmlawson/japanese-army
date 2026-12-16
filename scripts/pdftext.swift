// pdftext info <pdf>                      page count, text-layer sample, page labels
// pdftext ocr <pdf> <outdir> [from to]    text per page: p0001.txt (PDF page number), Apple Vision OCR
// pdftext layer <pdf> <outdir>            text per page from the PDF's own text layer
// (OCR_LANG=zh-Hans,en-US for other languages)
// pdftext png <pdf> <page> <out.png>      render one page to look at
import Foundation
import PDFKit
import Vision
import AppKit
let a = CommandLine.arguments
guard a.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: a[2])) else { print("cannot open"); exit(1) }
func render(_ p: PDFPage, _ target: CGFloat) -> CGImage? {
  let b = p.bounds(for: .cropBox), rot = p.rotation % 180 != 0
  let w = rot ? b.height : b.width, h = rot ? b.width : b.height, s = target / max(w, h)
  guard let c = CGContext(data: nil, width: Int(w*s), height: Int(h*s), bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return nil }
  c.setFillColor(.white); c.fill(CGRect(x: 0, y: 0, width: w*s, height: h*s)); c.scaleBy(x: s, y: s); p.draw(with: .cropBox, to: c); return c.makeImage()
}
func name(_ i: Int) -> String { String(format: "p%04d.txt", i + 1) }
switch a[1] {
case "info":
  var n = 0, withText = 0; for i in stride(from: 0, to: doc.pageCount, by: max(1, doc.pageCount/20)) { n += 1; if (doc.page(at: i)?.string ?? "").count > 300 { withText += 1 } }
  let m = doc.pageCount/2; print("pages \(doc.pageCount) text-layer \(withText)/\(n) label@\(m+1)=\(doc.page(at: m)?.label ?? "-")"); print((doc.page(at: m)?.string ?? "").prefix(500))
case "layer":
  for i in 0..<doc.pageCount { try? (doc.page(at: i)?.string ?? "").write(toFile: a[3] + "/" + name(i), atomically: true, encoding: .utf8) }
case "png":
  let img = render(doc.page(at: Int(a[3])! - 1)!, 1800)!; try NSBitmapImageRep(cgImage: img).representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[4]))
case "ocr":
  let f = a.count > 4 ? Int(a[4])! - 1 : 0, t = a.count > 5 ? Int(a[5])! : doc.pageCount
  for i in f..<min(t, doc.pageCount) { autoreleasepool {
    let out = a[3] + "/" + name(i); if FileManager.default.fileExists(atPath: out) { return }
    guard let p = doc.page(at: i), let img = render(p, 3000) else { return }
    let r = VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.usesLanguageCorrection = true; r.recognitionLanguages = (ProcessInfo.processInfo.environment["OCR_LANG"] ?? "en-US").split(separator: ",").map(String.init)
    try? VNImageRequestHandler(cgImage: img).perform([r])
    try? (r.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n").write(toFile: out, atomically: true, encoding: .utf8) } }
default: print("unknown") }
