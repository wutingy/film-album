import Foundation
import Vision
let a=CommandLine.arguments
let files=try String(contentsOfFile:a[1],encoding:.utf8).split(separator:"\n").map(String.init)
var out:[String:[String:Float]]=[:]
for f in files { autoreleasepool {
  let r=VNClassifyImageRequest(),h=VNDetectHumanRectanglesRequest();h.upperBodyOnly=false
  let u=URL(fileURLWithPath:f)
  do{try VNImageRequestHandler(url:u,options:[:]).perform([r,h])}catch{return}
  var d:[String:Float]=[:]
  for o in r.results ?? [] where o.confidence>0.12 {d[o.identifier]=o.confidence}
  for o in h.results ?? [] {d["_human"]=max(d["_human"] ?? 0,Float(o.boundingBox.height)*(o.confidence>0.5 ? 1:0))}
  out[u.deletingPathExtension().lastPathComponent]=d
}}
try JSONSerialization.data(withJSONObject:out).write(to:URL(fileURLWithPath:a[2]))
print(out.count)
