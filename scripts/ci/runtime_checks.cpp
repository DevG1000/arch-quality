// runtime_checks.cpp - H3 WP-5 B2/B3 runtime probes (non-blocking).
// Extends G0 kernel_smoke.cpp with topology (Euler) and closure checks.
// B5 (cross-version API compat) is emitted as SKIPPED; the Python aggregator records the reason.
#include <Standard_Version.hxx>
#include <BRepPrimAPI_MakeBox.hxx>
#include <BRepCheck_Analyzer.hxx>
#include <TopoDS_Shape.hxx>
#include <TopExp_Explorer.hxx>
#include <TopAbs_ShapeEnum.hxx>
#include <NCollection_IndexedMap.hxx>
#include <TopTools_ShapeMapHasher.hxx>
#include <TopExp.hxx>
#include <iostream>
#include <string>

static int count_shape(const TopoDS_Shape& s, TopAbs_ShapeEnum t) {
  NCollection_IndexedMap<TopoDS_Shape, TopTools_ShapeMapHasher> map;
  TopExp::MapShapes(s, t, map);
  return map.Extent();
}

int main() {
  TopoDS_Shape box = BRepPrimAPI_MakeBox(10.0, 20.0, 30.0).Shape();
  const int v = count_shape(box, TopAbs_VERTEX);
  const int e = count_shape(box, TopAbs_EDGE);
  const int f = count_shape(box, TopAbs_FACE);
  const int euler = v - e + f;
  BRepCheck_Analyzer analyzer(box);
  const bool valid = analyzer.IsValid();
  const std::string euler_status = (euler == 2) ? "PASS" : "WARN";
  const std::string closure_status = (valid && f == 6) ? "PASS" : "WARN";

  std::cout << "{\"occt_version\":\"" << OCC_VERSION_COMPLETE << "\",\"checks\":["
            << "{\"check\":\"euler\",\"status\":\"" << euler_status << "\","
            << "\"vertices\":" << v << ",\"edges\":" << e << ",\"faces\":" << f
            << ",\"euler\":" << euler << ",\"expected\":2},"
            << "{\"check\":\"closure\",\"status\":\"" << closure_status << "\","
            << "\"valid\":" << (valid ? "true" : "false") << ",\"faces\":" << f << "},"
            << "{\"check\":\"api_compat\",\"status\":\"KNOWN_HOLE\","
            << "\"reason\":\"dual OCCT build comparison not run in this job\","
            << "\"owner\":\"arch-quality\",\"target\":\"H4 WP-0 / H5\","
            << "\"requires\":\"OCCT 7.6.3 + 8.0.1 dual build (opt-in runtime-kernel-matrix)\","
            << "\"occt_version\":\"" << OCC_VERSION_COMPLETE << "\"}"
            << "]}" << std::endl;
  return 0;
}
