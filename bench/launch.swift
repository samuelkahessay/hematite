// Times an app from launch until its window stops changing, by watching the screen it opens on.
//
//   launch APP SECONDS X Y W H PNG [--env K=V]... [-- ARG...]
//
// X Y W H is where the app will put its window, in points from the main screen's top left. The
// screen that holds that place must not be the built-in one. The app starts in the background, and
// is killed at once if it shows a window on the built-in screen. Other apps that were already running
// are left out of the recording. "covered" says whether one of their windows was in front, which can slow
// an app's drawing. Prints one JSON line. The app keeps running, so its memory can be measured
// afterwards.
import AppKit
import ScreenCaptureKit

let args = CommandLine.arguments
func die(_ why: String) -> Never { FileHandle.standardError.write((why + "\n").data(using: .utf8)!); exit(1) }
guard args.count >= 8 else { die("usage: launch APP SECONDS X Y W H PNG [--env K=V]... [-- ARG...]") }
let app = URL(fileURLWithPath: args[1]), seconds = Double(args[2])!
let area = CGRect(x: Double(args[3])!, y: Double(args[4])!, width: Double(args[5])!, height: Double(args[6])!)
let png = URL(fileURLWithPath: args[7])
var env: [String: String] = [:], pass: [String] = []
var i = 8
while i < args.count {
  if args[i] == "--env" { let kv = args[i + 1].split(separator: "=", maxSplits: 1); env[String(kv[0])] = String(kv[1]); i += 2 }
  else if args[i] == "--" { pass = Array(args[(i + 1)...]); break } else { die("unknown argument \(args[i])") }
}

var ids = [CGDirectDisplayID](repeating: 0, count: 16), count: UInt32 = 0
CGGetActiveDisplayList(16, &ids, &count)
let screens = ids.prefix(Int(count))
guard let screen = screens.first(where: { CGDisplayBounds($0).contains(area) }) else { die("no screen holds that place") }
guard CGDisplayIsBuiltin(screen) == 0 else { die("that place is on the built-in screen") }
let forbidden = screens.filter { CGDisplayIsBuiltin($0) != 0 }.map { CGDisplayBounds($0) }
guard CGPreflightScreenCaptureAccess() else { die("no permission to record the screen") }

let clock = { () -> Double in Double(clock_gettime_nsec_np(CLOCK_UPTIME_RAW)) / 1e9 }
var base = mach_timebase_info(); mach_timebase_info(&base)

/// Brightness on a grid of cells, coarse enough that a blinking caret changes only one.
struct Frame { let at: Double; let cells: [Int16] }
let columns = 100, rows = 65
final class Eye: NSObject, SCStreamOutput {
  var frames: [Frame] = []
  var last: CVPixelBuffer?
  func stream(_ s: SCStream, didOutputSampleBuffer b: CMSampleBuffer, of type: SCStreamOutputType) {
    guard let info = (CMSampleBufferGetSampleAttachmentsArray(b, createIfNecessary: false) as? [[SCStreamFrameInfo: Any]])?.first,
      let raw = info[.status] as? Int, SCFrameStatus(rawValue: raw) == .complete,
      let shown = info[.displayTime] as? UInt64, let p = b.imageBuffer else { return }
    CVPixelBufferLockBaseAddress(p, .readOnly); defer { CVPixelBufferUnlockBaseAddress(p, .readOnly) }
    let w = CVPixelBufferGetWidth(p), h = CVPixelBufferGetHeight(p), row = CVPixelBufferGetBytesPerRow(p)
    let px = CVPixelBufferGetBaseAddress(p)!.assumingMemoryBound(to: UInt8.self)
    var cells = [Int16](repeating: 0, count: columns * rows)
    for r in 0..<rows { for c in 0..<columns {
      var sum = 0, n = 0
      for y in stride(from: r * h / rows, to: (r + 1) * h / rows, by: 2) { for x in stride(from: c * w / columns, to: (c + 1) * w / columns, by: 2) {
        let q = px + y * row + x * 4; sum += Int(q[0]) + Int(q[1]) + Int(q[2]); n += 3 } }
      cells[r * columns + c] = Int16(sum / max(n, 1)) } }
    frames.append(Frame(at: Double(shown) * Double(base.numer) / Double(base.denom) / 1e9, cells: cells)); last = p
  }
}
/// How many cells differ visibly.
func differ(_ a: Frame, _ b: Frame) -> Int { zip(a.cells, b.cells).reduce(0) { $0 + (abs($1.0 - $1.1) > 3 ? 1 : 0) } }

let eye = Eye(), queue = DispatchQueue(label: "eye", qos: .userInteractive)
let front = NSWorkspace.shared.frontmostApplication
var pid: pid_t = 0, stole = false, trespass = false, covered = false
/// When the app's window was first on screen, and when macOS started the process.
var listed: Double?, begun: Double?

/// When a process started, on the same clock as the frames.
func startTime(_ p: pid_t) -> Double? {
  var i = proc_bsdinfo()
  guard proc_pidinfo(p, PROC_PIDTBSDINFO, 0, &i, Int32(MemoryLayout<proc_bsdinfo>.size)) > 0 else { return nil }
  return clock() - (Date().timeIntervalSince1970 - Double(i.pbi_start_tvsec) - Double(i.pbi_start_tvusec) / 1e6) }
func parent(_ p: pid_t) -> pid_t {
  var i = proc_bsdinfo(); return proc_pidinfo(p, PROC_PIDTBSDINFO, 0, &i, Int32(MemoryLayout<proc_bsdinfo>.size)) > 0 ? pid_t(i.pbi_ppid) : 0 }
/// Kills the app if it shows a window on the built-in screen, and notes windows of others in front of it.
func guardScreen() {
  var others = false
  for w in CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as! [[String: Any]] {
    let owner = w[kCGWindowOwnerPID as String] as! pid_t
    guard (w[kCGWindowLayer as String] as! Int) == 0 else { continue }
    let b = CGRect(dictionaryRepresentation: w[kCGWindowBounds as String] as! CFDictionary)!
    guard owner == pid || parent(owner) == pid else { others = others || b.intersects(area); continue }
    if others { covered = true }
    if listed == nil { listed = clock() }
    if (w[kCGWindowAlpha as String] as! Double) > 0, forbidden.contains(where: { $0.intersects(b) }) { trespass = true; kill(pid, SIGKILL) } }
}

Task {
  do {
    let all = try await SCShareableContent.excludingDesktopWindows(false, onScreenWindowsOnly: true)
    let config = SCStreamConfiguration(), bounds = CGDisplayBounds(screen)
    config.sourceRect = area.offsetBy(dx: -bounds.minX, dy: -bounds.minY)
    config.width = Int(area.width); config.height = Int(area.height)
    config.minimumFrameInterval = CMTime(value: 1, timescale: 240); config.queueDepth = 8; config.showsCursor = false
    config.pixelFormat = kCVPixelFormatType_32BGRA
    let mine = Bundle(url: app)?.bundleIdentifier
    let others = all.applications.filter { $0.bundleIdentifier != mine }
    let stream = SCStream(filter: SCContentFilter(display: all.displays.first { $0.displayID == screen }!, excludingApplications: others, exceptingWindows: []), configuration: config, delegate: nil)
    try stream.addStreamOutput(eye, type: .screen, sampleHandlerQueue: queue)
    try await stream.startCapture()
    try await Task.sleep(for: .seconds(0.5))

    let open = NSWorkspace.OpenConfiguration()
    open.activates = false; open.createsNewApplicationInstance = true; open.addsToRecentItems = false
    open.arguments = pass; open.environment = env
    let start = clock()
    pid = try await NSWorkspace.shared.openApplication(at: app, configuration: open).processIdentifier
    let answered = clock()
    begun = startTime(pid)
    while clock() - start < seconds && !trespass {
      guardScreen()
      if NSWorkspace.shared.frontmostApplication?.processIdentifier == pid { stole = true; front?.activate() }
      try await Task.sleep(for: .milliseconds(4))
    }
    try await stream.stopCapture()
    queue.sync {}
    if trespass { die("killed: it opened a window on the built-in screen") }
    guard let before = eye.frames.last(where: { $0.at < start }), let end = eye.frames.last, let image = eye.last else { die("nothing was recorded") }
    let after = eye.frames.filter { $0.at >= start }
    let shown = after.first { differ($0, before) > columns * rows / 4 }
    let unsettled = after.last { differ($0, end) > 12 }
    let done = after.first { $0.at > (unsettled?.at ?? start) && differ($0, end) <= 12 }
    let rep = NSBitmapImageRep(ciImage: CIImage(cvPixelBuffer: image))
    try rep.representation(using: .png, properties: [:])!.write(to: png)
    func ms(_ t: Double?) -> String { t.map { String(Int((($0 - start) * 1000).rounded())) } ?? "null" }
    print("{\"pid\": \(pid), \"process_ms\": \(ms(begun)), \"answered_ms\": \(ms(answered)), \"listed_ms\": \(ms(listed)), \"window_ms\": \(ms(shown?.at)), \"complete_ms\": \(ms(done?.at)), \"frames\": \(after.count), \"stole_focus\": \(stole), \"covered\": \(covered)}")
    exit(0)
  } catch { die("failed: \(error)") }
}
NSApplication.shared.setActivationPolicy(.prohibited)
RunLoop.main.run()
