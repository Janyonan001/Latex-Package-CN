$ErrorActionPreference = 'Continue'
$outDir = 'F:\pgf\_lua_batches\'
if (-not (Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir -Force | Out-Null }
Remove-Item ($outDir + '*.txt') -Force -ErrorAction SilentlyContinue

function Write-Batch([string]$name, [string[]]$paths) {
    $path = $outDir + $name + '.txt'
    $paths | Set-Content $path -Encoding UTF8
    $bytes = ($paths | ForEach-Object { (Get-Item $_).Length } | Measure-Object -Sum).Sum
    "$name : $($paths.Count) files, $bytes bytes"
}

$targets = Get-Content 'F:\pgf\_lua_targets.txt' -Encoding UTF8
$pgfLua = 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf.lua'
$controlDoc = 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\control\doc.lua'
$circularDoc = 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\circular\doc.lua'
$treesDoc   = 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\trees\doc.lua'
$all = $targets + $pgfLua + $controlDoc + $circularDoc + $treesDoc
$all = $all | Sort-Object -Unique

# --- batch definitions (absolute paths) ---
$b1 = @('gd\doc\ogdf\energybased.lua','gd\doc\ogdf\energybased\FastMultipoleEmbedder.lua','gd\doc\ogdf\energybased\FMMMLayout.lua','gd\doc\ogdf\energybased\GEMLayout.lua','gd\doc\ogdf\energybased\MultilevelLayout.lua','gd\doc\ogdf\energybased\SpringEmbedderFR.lua','gd\doc\ogdf\energybased\SpringEmbedderFRExact.lua','gd\doc\ogdf\energybased\SpringEmbedderKK.lua','gd\doc\ogdf\energybased\multilevelmixer\BarycenterPlacer.lua','gd\doc\ogdf\energybased\multilevelmixer\CirclePlacer.lua','gd\doc\ogdf\energybased\multilevelmixer\EdgeCoverMerger.lua','gd\doc\ogdf\energybased\multilevelmixer\IndependentSetMerger.lua','gd\doc\ogdf\energybased\multilevelmixer\LocalBiconnectedMerger.lua','gd\doc\ogdf\energybased\multilevelmixer\MatchingMerger.lua','gd\doc\ogdf\energybased\multilevelmixer\MedianPlacer.lua','gd\doc\ogdf\energybased\multilevelmixer\RandomMerger.lua','gd\doc\ogdf\energybased\multilevelmixer\RandomPlacer.lua','gd\doc\ogdf\energybased\multilevelmixer\SolarMerger.lua','gd\doc\ogdf\energybased\multilevelmixer\SolarPlacer.lua','gd\doc\ogdf\energybased\multilevelmixer\ZeroPlacer.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'B1_ogdf_energybased' $b1

$b2 = @('gd\doc\ogdf\layered.lua','gd\doc\ogdf\layered\BarycenterHeuristic.lua','gd\doc\ogdf\layered\CoffmanGrahamRanking.lua','gd\doc\ogdf\layered\DfsAcyclicSubgraph.lua','gd\doc\ogdf\layered\FastHierarchyLayout.lua','gd\doc\ogdf\layered\FastSimpleHierarchyLayout.lua','gd\doc\ogdf\layered\GreedyCycleRemoval.lua','gd\doc\ogdf\layered\GreedyInsertHeuristic.lua','gd\doc\ogdf\layered\LongestPathRanking.lua','gd\doc\ogdf\layered\MedianHeuristic.lua','gd\doc\ogdf\layered\OptimalRanking.lua','gd\doc\ogdf\layered\SiftingHeuristic.lua','gd\doc\ogdf\layered\SplitHeuristic.lua','gd\doc\ogdf\layered\SugiyamaLayout.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'B2_ogdf_layered' $b2

$b3 = @('gd\doc\ogdf\misclayout.lua','gd\doc\ogdf\misclayout\BalloonLayout.lua','gd\doc\ogdf\misclayout\CircularLayout.lua','gd\doc\ogdf\module\AcyclicSubgraphModule.lua','gd\doc\ogdf\module\HierarchyLayoutModule.lua','gd\doc\ogdf\module\InitialPlacer.lua','gd\doc\ogdf\module\MultilevelBuilder.lua','gd\doc\ogdf\module\RankingModule.lua','gd\doc\ogdf\module\TwoLayerCrossMin.lua','gd\doc\ogdf\planarity.lua','gd\doc\ogdf\planarity\PlanarizationLayout.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'B3_ogdf_misc_module_planarity' $b3

$d = @('C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\doc.lua', $controlDoc, $circularDoc, $treesDoc, 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\circular\library.lua', 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\circular\Tantau2012.lua')
Write-Batch 'D_doc_core' $d

$c1 = @('gd\interface\InterfaceToAlgorithms.lua','gd\interface\InterfaceToDisplay.lua','gd\interface\InterfaceCore.lua','gd\interface\Scope.lua','gd\bindings\BindingToPGF.lua','gd\bindings\Binding.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'C1_interface_bindings' $c1

$c2 = @('gd\model\Path.lua','gd\model\Digraph.lua','gd\model\Arc.lua','gd\model\Vertex.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'C2_model_big' $c2

$c3 = @($pgfLua, 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\model\Coordinate.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\model\Collection.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\model\Edge.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\model\Hyperedge.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\lib.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\lib\PriorityQueue.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\lib\Event.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\lib\Storage.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\lib\Transform.lua','C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\gd\lib\LookupTable.lua')
Write-Batch 'C3_model_small_lib' $c3

$c4a = @('gd\control\LayoutPipeline.lua','gd\control\ComponentAlign.lua','gd\control\Distances.lua','gd\control\Orientation.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'C4a_control_big' $c4a

$c4b = @('gd\control\Components.lua','gd\control\NodeAnchors.lua','gd\control\library.lua','gd\control\ComponentDistance.lua','gd\control\FineTune.lua','gd\control\ComponentOrder.lua','gd\control\Anchoring.lua','gd\control\ComponentDirection.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'C4b_control_small' $c4b

$c5 = @('gd\force\ControlCoarsening.lua','gd\force\ControlDeclare.lua','gd\force\ControlElectric.lua','gd\force\ControlIteration.lua','gd\force\ControlSprings.lua','gd\force\ControlStart.lua','gd\force\library.lua','gd\force\SpringElectricalHu2006.lua','gd\force\SpringElectricalLayouts.lua','gd\force\SpringElectricalWalshaw2000.lua','gd\force\SpringHu2006.lua','gd\force\SpringLayouts.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'C5_force' $c5

$c6 = @('gd\phylogenetics\AuthorDefinedPhylogeny.lua','gd\phylogenetics\BalancedMinimumEvolution.lua','gd\phylogenetics\BalancedNearestNeighbourInterchange.lua','gd\phylogenetics\library.lua','gd\phylogenetics\Maeusle2012.lua','gd\phylogenetics\PhylogeneticTree.lua','gd\phylogenetics\SokalMichener1958.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'C6_phylogenetics' $c6

$c7 = @('gd\trees\ChildSpec.lua','gd\trees\library.lua','gd\trees\ReingoldTilford1981.lua','gd\trees\SpanningTreeComputation.lua','gd\layered\crossing_minimization.lua','gd\layered\cycle_removal.lua','gd\layered\edge_routing.lua','gd\layered\library.lua','gd\layered\node_positioning.lua','gd\layered\node_ranking.lua','gd\layered\Sugiyama.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'C7_trees_layered' $c7

$c8 = @('gd\routing\Hints.lua','gd\routing\library.lua','gd\routing\NecklaceRouting.lua','gd\examples\library.lua','gd\examples\SimpleDemo.lua','gd\examples\SimpleEdgeDemo.lua','gd\examples\SimpleHuffman.lua','gd\ogdf\library.lua') | ForEach-Object { 'C:\texlive\2026\texmf-dist\tex\generic\pgf\graphdrawing\lua\pgf\' + $_ }
Write-Batch 'C8_routing_examples' $c8

'--- coverage check ---'
$batched = ($b1 + $b2 + $b3 + $d + $c1 + $c2 + $c3 + $c4a + $c4b + $c5 + $c6 + $c7 + $c8)
$dup = $batched | Group-Object | Where-Object { $_.Count -gt 1 }
if ($dup) { 'DUPLICATES: ' + (($dup | ForEach-Object { $_.Name }) -join '; ') } else { 'no duplicates' }
$miss = $all | Where-Object { $_ -notin $batched }
if ($miss) { 'MISSING: ' + ($miss -join '; ') } else { 'all ' + $all.Count + ' targets covered exactly once' }
