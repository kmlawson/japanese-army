import Foundation
import PDFKit
import AppKit
let a = CommandLine.arguments
let doc = PDFDocument(url: URL(fileURLWithPath: a[1]))!
let pg = doc.page(at: Int(a[2])!-1)!
let scale = CGFloat(Double(a[4])!)
let r = pg.bounds(for: .mediaBox)
let w = Int(r.width*scale), h = Int(r.height*scale)
let cs = CGColorSpaceCreateDeviceRGB()
let ctx = CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.setFillColor(CGColor(red:1,green:1,blue:1,alpha:1)); ctx.fill(CGRect(x:0,y:0,width:w,height:h))
ctx.scaleBy(x:scale,y:scale)
pg.draw(with:.mediaBox,to:ctx)
let img = ctx.makeImage()!
let rep = NSBitmapImageRep(cgImage:img)
try! rep.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:a[3]))
print(w,h)
