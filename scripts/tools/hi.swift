import PDFKit
import AppKit
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
let p = doc.page(at: Int(a[2])! - 1)!
let b = p.bounds(for: .cropBox)
let s = CGFloat(Double(a[3])!) / b.width
let w = Int(b.width*s), h = Int(b.height*s)
let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
c.setFillColor(.white); c.fill(CGRect(x:0,y:0,width:w,height:h)); c.scaleBy(x:s,y:s); p.draw(with:.cropBox,to:c)
let img = c.makeImage()!
func save(_ r: CGRect, _ f: String){ try! NSBitmapImageRep(cgImage: img.cropping(to: r)!).representation(using:.png, properties:[:])!.write(to: URL(fileURLWithPath:f)) }
save(CGRect(x:0,y:0,width:w/2,height:h), a[4]+"L.png")
save(CGRect(x:w/2,y:0,width:w-w/2,height:h), a[4]+"R.png")
print(w,h)
