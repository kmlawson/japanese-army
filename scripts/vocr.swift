// OCR for scanned books, including vertical Japanese and Chinese (Vision's document recognizer, macOS 26+).
// usage: vocr <pdf> <outdir> [firstPage] [lastPage]   env OCR_LANG=ja-JP (comma list). Writes pNNNN.txt per PDF page; skips pages done.
import Vision
import PDFKit
import AppKit
let a = CommandLine.arguments
guard a.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { print("usage: vocr <pdf> <outdir> [first] [last]"); exit(1) }
let out = a[2], f = a.count > 3 ? Int(a[3])! - 1 : 0, t = a.count > 4 ? min(Int(a[4])!, doc.pageCount) : doc.pageCount
let langs = (ProcessInfo.processInfo.environment["OCR_LANG"] ?? "ja-JP").split(separator: ",").map { Locale.Language(identifier: String($0)) }
try? FileManager.default.createDirectory(atPath: out, withIntermediateDirectories: true)
func render(_ p: PDFPage, _ target: CGFloat) -> CGImage? {
  let b = p.bounds(for: .cropBox), rot = p.rotation % 180 != 0
  let w = rot ? b.height : b.width, h = rot ? b.width : b.height, s = target / max(w, h)
  guard let c = CGContext(data: nil, width: Int(w*s), height: Int(h*s), bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return nil }
  c.setFillColor(.white); c.fill(CGRect(x: 0, y: 0, width: w*s, height: h*s)); c.scaleBy(x: s, y: s); p.draw(with: .cropBox, to: c); return c.makeImage()
}
Task {
  for i in f..<t {
    let path = out + "/" + String(format: "p%04d.txt", i + 1)
    if FileManager.default.fileExists(atPath: path) { continue }
    guard let p = doc.page(at: i), let img = render(p, 3200) else { continue }
    var req = RecognizeDocumentsRequest(); req.textRecognitionOptions.recognitionLanguages = langs
    var text = ""
    if let docs = try? await req.perform(on: img) { text = docs.map { $0.document.text.transcript }.joined(separator: "\n") }
    try? text.write(toFile: path, atomically: true, encoding: .utf8)
    if (i + 1) % 25 == 0 { print("page \(i + 1)/\(t)") }
  }
  exit(0)
}
dispatchMain()
