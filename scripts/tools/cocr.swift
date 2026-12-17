import Foundation
import PDFKit
import AppKit
import Vision
// cocr <pdf> <page> <target> <x0> <y0> <x1> <y1> [out.png]
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
let p = doc.page(at: Int(a[2])!-1)!
let t = CGFloat(Double(a[3])!)
let b = p.bounds(for: .cropBox), s = t/max(b.width,b.height)
let W = Int(b.width*s), H = Int(b.height*s)
let c = CGContext(data:nil,width:W,height:H,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
c.setFillColor(.white); c.fill(CGRect(x:0,y:0,width:W,height:H)); c.scaleBy(x:s,y:s); p.draw(with:.cropBox,to:c)
let img = c.makeImage()!
let x0=Double(a[4])!,y0=Double(a[5])!,x1=Double(a[6])!,y1=Double(a[7])!
let r = CGRect(x:x0*Double(W),y:y0*Double(H),width:(x1-x0)*Double(W),height:(y1-y0)*Double(H))
let o = img.cropping(to:r)!
if a.count > 8 { try NSBitmapImageRep(cgImage:o).representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:a[8])) }
Task {
  var req = RecognizeDocumentsRequest(); req.textRecognitionOptions.recognitionLanguages = [Locale.Language(identifier:"ja-JP")]
  let docs = try await req.perform(on: o)
  print(docs.map{$0.document.text.transcript}.joined(separator:"\n"))
  exit(0)
}
dispatchMain()
