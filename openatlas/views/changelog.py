from flask import render_template
from flask_babel import gettext as _

from openatlas import app
# pylint: disable=too-many-lines


@app.route('/changelog')
def index_changelog() -> str:
    return render_template(
        'index/changelog.html',
        title=_('changelog'),
        crumbs=[_('changelog')],
        versions=versions)


versions = {
    '9.8.0': ['TBA', {}],
    '9.7.0': ['2027-01-01', {
        'feature': {
            '2907': 'Improved reference system views',
            '2643': 'Import functions for reference systems',
            '2824': 'Unlink entities from annotations',
            '2874': 'Merge OpenAtlas classes Place and Object location',
            '2930': 'API: Lightweight health check endpoint'},
        'fix': {
            '2937': 'Security issues'}}],
    '9.6.0': ['2026-12-01', {
        'feature': {
            '2156': 'Expanded date options',
            '2885': 'API: Phonetic name search',
            '2894': 'ORCID external reference system',
            '2895': 'ROR as external reference system',
            '2899': 'IIIF georeferencing and Allmaps',
            '2898': 'Refactor and minor improvements'},
        'fix': {
            '2908': 'Inconsistent end date display at involvement'}}],
    '9.5.0': ['2026-11-06', {
        'feature': {
            '2743': 'Add creation event for sources',
            '2441': 'Overview of text annotations',
            '2865': 'Adaption of bootstrap autocomplete',
            '2420': 'Import script for OpenAtlas projects',
            '2896': 'Improvements for profile images',
            '2861': 'API: Format selection strategy',
            '2344': 'API: Replace python-flasgger',
            '2093': 'API: New and faster object serialization',
            '1749': 'API: Test systems for API',
            '2869': 'API: Endpoints redesign',
            '2854': 'ARCHE: Add checksum file',
            '2875': 'Remove database field model.entity.cidoc_class_code',
            '2725': 'New container with Gunicorn',
            '2866':	'Refactor get_info() functions',
            '2883': 'Refactor and minor improvements'},
        'fix': {
            '2889': 'Annotation moves'}}],
    '9.4.0': ['2026-08-01', {
        'feature': {
            '924': 'Multi instance capability',
            '2855': 'Scrollable lists for external reference systems',
            '2601': 'External reference system for DOI',
            '2627': 'External reference system for Kulturpool',
            '2809': 'External reference system for VIAF',
            '2810': 'External reference system for Getty AAT',
            '2812': 'External reference system for ChronOntology',
            '2613': 'ARCHE export: SQL dump',
            '2864': 'API: 0.4.15',
            '2704': 'Additional database indexes for performance',
            '2867': 'Podman instead Docker, software agnostic configuration',
            '2780': 'Remove file table',
            '2699': 'Update manual examples',
            '2816': 'Refactor and minor improvements'},
        'fix': {
            '2848': 'Error making a type without classes required',
            '2849': 'API: presentation view references',
            '2853': 'API: PV place hierarchy get wrong types',
            '2856': 'URIs encoding error in API responses in Turtle format'}}],
    '9.3.2': ['2026-06-17', {
        'fix': {
            '2826': 'API: Outdated information for network'}}],
    '9.3.1': ['2026-06-12', {
        'fix': {
            '2822': 'GeoNames import does not work',
            '2821': 'Problem while entering new types/type hierarchy'}}],
    '9.3.0': ['2026-05-27', {
        'feature': {
            '2600': 'External references for references',
            '2718': 'Renaming OpenAtlas classes',
            '2796': 'Integration of UUID',
            '2775': 'Advanced image validation',
            '2781': 'Display OpenAtlas class at entity detail views',
            '2705': 'Case study system type',
            '2525': 'API: OpenAtlas to OpenAtlas interface',
            '2319': 'API: OpenAtlas to APIS interface',
            '2803': 'API: Refined linked.art format',
            '2773': 'API: Generic functions for reference systems',
            '2774': 'Vocabs: include external links',
            '2782': 'Vocabs: Import top collection as type',
            '2779': 'Replace fuzzywuzzy with RapidFuzz',
            '2802': 'ACDH GitHub tests fail if hyphen in branch name',
            '2790': 'Refactor and minor improvements'},
        'fix': {
            '2789': 'Missing start/end dates in some tabs',
            '2801': 'Type issues'}}],
    '9.2.0': ['2026-04-15', {
        'feature': {
            '2570': 'Improved tracking of file creator and license holder',
            '2716': 'Improved count view at type trees',
            '2730': 'Force browser to reload npm libs',
            '2767': 'Improved data check performance',
            '2602': 'Manual: types import via CSV and examples',
            '2726': 'Manual: improved API and import sections',
            '2742': 'API: 0.4.13',
            '2722': 'API: Download geometries as .gpkg',
            '2723': 'API: CSV export geometries',
            '2744': 'API: Add typeIDS to network',
            '2759': 'Refactor and minor improvements'},
        'fix': {
            '2770': 'Binaries called without absolute paths, silent failures',
            '2740': 'Error at network view'}}],
    '9.1.1': ['2026-02-11', {
        'fix': {
            '2729': 'Installation and other minor issues'}}],
    '9.1.0': ['2026-02-06', {
        'feature': {
            '2505': 'Custom place hierarchies',
            '2290': 'Cadaster API (kataster.bev.gv.at)',
            '2713': 'Improved information carrier functionality',
            '2700': 'Restructured data integrity check',
            '2703': 'Removed overlay option',
            '2720': 'Updated Catalan and Spanish translations',
            '2698': 'Update NPM libraries',
            '2706': 'API 0.4.12',
            '2695': 'Refactor and minor improvements'},
        'fix': {
            '2714': 'View jumping at table select fields'}}],
    '9.0.0': ['2026-01-01', {
        'feature': {
            '2464': 'OpenAtlas major version 9.0.0',
            '2343': 'Update OpenAtlas software to Debian 13 (Trixie)',
            '2634': 'Removal of creation and event class, changed acquisition',
            '2675': 'New tab layout',
            '2649': 'New buttons layout',
            '2589': 'Color coding for map',
            '2640': 'Improved layout to display reference systems',
            '2442': 'Text annotation: show orphans',
            '2693': 'Updated Catalan and Spanish translations',
            '2510': 'Manual: document dates and type_id at links',
            '2657': 'API: 0.14.11',
            '2478': 'API: Format for tables',
            '2681': 'API: Additional columns for sorting'}}],
    '8.15.1': ['2025-11-17', {
        'fix': {
            '2679': 'API: Duplicated operationId in OpenAPI',
            '2668': 'ARCHE: Solve proxy issues'}}],
    '8.15.0': ['2025-11-15', {
        'feature': {
            '2593': 'File checker',
            '2551': 'Admin interface for generating RDF dumps',
            '2568': 'Admin interface for generating ARCHE dumps',
            '2580': 'Report generation for ARCHE import issues',
            '2590': 'Bigger info button',
            '2626': 'API: 0.4.10',
            '2466': 'API: Export files with ARCHE RDF metadata',
            '2619': 'API: Presentation view get root references',
            '2660': 'API: Presentation view adaption',
            '2632': 'Refactor and minor improvements'},
        'fix': {
            '2625': 'API: Empty count in /type_tree/ endpoint',
            '2668': 'API: Wrong group start/end for LOUD',
            '2621': 'API: Irrelevant entries at entity_presentation_view '}}],
    '8.14.0': ['2025-09-02', {
        'feature': {
            '2605': 'Display root type id',
            '2606': 'Handling unnecessary white spaces in CSV imports',
            '2596': 'Finished Polish translation',
            '2598': 'Refactor and minor improvements'},
        'fix': {
            '2575': 'Text annotation: Layout issues',
            '2579': 'Text annotation: Display issue at update',
            '2599': 'Broken Wikidata info function'}}],
    '8.13.0': ['2025-08-19', {
        'feature': {
            '2592': 'Polish UI translations',
            '2571': 'Update Catalan and Spanish translations',
            '2574': 'Update French translations',
            '2562': 'API: 0.4.9',
            '2434': 'API: Text annotation for presentation view',
            '2563': 'API: Presentation view improvements',
            '2595': 'Security improvements',
            '2578': 'Refactor and minor improvements'},
        'fix': {
            '2586': 'API: Problems with linked_to_ids at Network visualisation'
        }}],
    '8.12.1': ['2025-06-29', {
        'feature': {
            '2569': 'New login error messages'}}],
    '8.12.0': ['2025-06-09', {
        'feature': {
            '2507': 'Link button for reference at artifact tab',
            '2553': 'Removal of the SQL interface',
            '2554': 'Refining input validation',
            '2527': 'API: 0.4.8',
            '2526': 'API: Ego network visualization',
            '2477': 'API: Presentation view improvements',
            '2467': 'API: Enriched RDF dump',
            '2532': 'Replace nose tests with pytest',
            '2499':
                'Bundled Docker Image for OpenAtlas and OpenAtlas Discovery',
            '2555': 'Change installation, remove OpenAtlas user',
            '2523': 'Refactor and minor improvements'},
        'fix': {
            '2437': 'Text annotation: widget line break bug',
            '2489': "API: user with token can't be deleted",
            '2509': 'Wrong focus in edit view',
            '2524': 'Automatic scroll to insert/save button'}}],
    '8.11.0': ['2025-04-18', {
        'feature': {
            '2492': 'Performance improvement',
            '2416': 'Import of types',
            '2502': 'Link artifacts via the artifact tab in the file view',
            '2494': 'API: 0.4.7',
            '2491': 'API: New endpoint "chained_events"',
            '2495': 'API: Simple search endpoint',
            '2485': 'Refactor and minor improvements'},
        'fix': {
            '2501': 'Error when using ampersand (sometimes)',
            '2504': 'Artifact not selected when adding an event',
            '2506': 'Missing translations'}}],
    '8.10.1': ['2025-02-21', {
        'fix': {
            '2481': 'Line breaks missing when copying to annotation widget',
            '2482': 'Tabs: missing translations',
            '2484': 'API: OpenAPI set geometry not required and nullable',
            '2488': 'Improved user input validation'}}],
    '8.10.0': ['2025-02-14', {
        'feature': {
            '2417': 'Make count from tabs more visible',
            '2430': 'Override presentation site URLs',
            '2479': 'API: 0.4.6',
            '1233': 'API: External Authentication',
            '2450': 'API: Custom endpoint for presentation sites',
            '2415': 'Manual: How to report an issue',
            '2419': 'Documentation: publication page',
            '2444': 'Refactor and minor improvements'},
        'fix': {
            '2468': "Some entities created in place tabs don't get linked"}}],
    '8.9.0': ['2025-01-01', {
        'feature': {
            '2079': 'Text annotation',
            '2369': 'Text annotation widget',
            '2433': 'Link artifact from tab at source',
            '2389': 'Activity log for entities',
            '2381': 'Import only year dates',
            '2421': 'Update CIDOC CRM to 7.1.3',
            '2390': 'More hints about usage at sources',
            '2391': 'IIIF: Additional information for the manifest',
            '2377': 'Refactor and minor improvements'},
        'fix': {
            '2443': 'Incorrect file statistic'}}],
    '8.8.0': ['2024-10-31', {
        'feature': {
            '2349': 'Stronger hints that notes are not part of the model',
            '2353': 'Link to reference origin IDs at import',
            '2354': 'Page field of reference import should allow spaces',
            '2361': 'Change label and location for presentation site links',
            '2365': 'API 0.4.5',
            '2351': 'Refactor and minor improvements'},
        'fix': {
            '2355': 'Deployment error at ACDH-CH repository',
            '2357': 'Wrong direction for reference links to files',
            '2371': 'Broken export functions'}}],
    '8.7.0': ['2024-09-19', {
        'feature': {
            '2339': 'Dates: additional checks',
            '2346': 'API: 0.4.4',
            '2297': 'API: Add file license links for IIIF Manifest',
            '2317': 'API: Wrong search operators in OpenAPI file',
            '2321': 'API: Missing places in network endpoint',
            '2338': 'Refactor and minor improvements'},
        'fix': {
            '2348': 'Wrong link between Source and Place',
            '2314': 'Links in annotation may use wrong domain'}}],
    '8.6.1': ['2024-08-14', {
        'feature': {
            '2337': 'Configurable proxy server',
            '2336': 'CA and ES translation corrected'}}],
    '8.6.0': ['2024-08-10', {
        'feature': {
            '2320': 'Display external info',
            '2325': 'Add external reference system GND',
            '2322': 'Update Catalan and Spanish translations',
            '2328': 'Display more information of sub classes',
            '2327': 'Larger description field',
            '2299': 'Refactor and minor improvements'}}],
    '8.5.0': ['2024-06-01', {
        'feature': {
            '2277': 'References for types',
            '2129': 'Attributions for files',
            '2105': 'New file license system',
            '2288': 'Import entities to existing hierarchy',
            '2271': 'API: 0.4.3',
            '2294': 'API: Adapt public sharing of files',
            '2273': 'API: Endpoint to retrieve all available CIDOC properties',
            '2274': 'API: Endpoint to get related entities',
            '2272': 'Refactor and minor improvements'},
        'fix': {
            '2278': 'Import Place Hierarchy'}}],
    '8.4.1': ['2024-05-14', {
        'fix': {
            '2280': 'Dynamic type add not working for single types'}}],
    '8.4.0': ['2024-05-05', {
        'feature': {
            '2261': 'Option to prevent selection of a type',
            '2158': 'Georeferencing files for multiple places (overlay)',
            '2157': 'Dates: improved autocomplete',
            '2244': 'Import of place hierarchy',
            '2265': 'Import WTK multi geometries',
            '2223': 'Improved forms',
            '2246': 'Sorting of related entities in views and forms',
            '2133': 'Better file stats',
            '2152': 'Annotations: check orphan function',
            '2269': 'Updated French translations',
            '2249': 'API: 0.4.2',
            '2200': 'API: Expand LPF format',
            '1980': 'API: Improve LOUD',
            '2251':
                'Presentation sites: change entity/id endpoint to entities/id',
            '2248': 'Refactor and minor improvements'}}],
    '8.3.0': ['2024-04-01', {
        'feature': {
            '1567': 'Enhanced Import',
            '2193': 'Import artifacts',
            '2126': 'IIIF: Polygons for annotation selection',
            '2106': 'IIIF: Delete IIIF images',
            '2146': 'IIIF: Display hints for possible problems',
            '2228': 'API: Swagger UI adaptation',
            '2241': 'Manual: Subordinate artifacts (and places)'}}],
    '8.2.1': ['2024-03-04', {
        'fix': {
            '2184': 'Directory for processed files not writable'}}],
    '8.2.0': ['2024-03-02', {
        'feature': {
            '2186': 'Move file item from admin area to menu',
            '1475': 'Archaeological demo version',
            '1047': 'Enter WKT geometries',
            '2190': 'Server side compression',
            '2089': 'IIIF: Displaying images from an entity',
            '2166': 'IIIF: Include linked entities in annotation manifest',
            '2173': 'API: classes translation',
            '1542': 'OpenAtlas on Kubernetes',
            '2187': 'Manual: FAQs about multiple projects and data access',
            '2168': 'Refactor and minor improvements'},
        'fix': {
            '2224': 'Password cannot be revealed'}}],
    '8.1.1': ['2024-02-02', {
        'fix': {
            '2172': 'Minor issue at annotation update form'}}],
    '8.1.0': ['2024-01-27', {
        'feature': {
            '1910': 'IIIF: Image annotation',
            '2107': 'IIIF: Automatically convert image files to IIIF',
            '2159': 'Update Catalan and Spanish translations',
            '2149': 'Refactor and minor improvements'}}],
    '8.0.1': ['2024-01-16', {
        'fix': {
            '2155': 'Checkboxes in checkbox groups are disabled'}}],
    '8.0.0': ['2024-01-01', {
        'feature': {
            '2038': 'Update OpenAtlas software to Debian bookworm',
            '1834': 'Solve confusing actor relations at move event',
            '2096': 'Add presentation site links in backend',
            '2054': 'Remove content for presentation sites',
            '2108': 'IIIF: check for orphaned files',
            '2143': 'API: E53 types in geojson formats',
            '2112': 'Refactor and minor improvements'}}],
    '7.17.4': ['2023-11-17', {
        'fix': {
            '2124': 'No modifications at preceding event'}}],
    '7.17.3': ['2023-11-13', {
        'fix': {
            '2117': 'Modification events not showing at artifact view',
            '2118': 'Wrong listing of type orphans'}}],
    '7.17.2': ['2023-11-09', {
        'fix': {
            '2114': 'JavaScript datatable error'}}],
    '7.17.1': ['2023-11-06', {
        'fix': {
            '2110': 'API: licensed file overview broken',
            '2109': 'Manual: Missing API version 0.4 section'}}],
    '7.17.0': ['2023-11-05', {
        'feature': {
            '2070': 'Modification (E11) for Place (E18)',
            '2026': 'External reference systems for type hierarchies',
            '2045': 'Performance',
            '1909': 'IIIF image API server',
            '2064': 'IIIF viewer integration',
            '2067': 'IIIF presentation API',
            '2062': 'IIIF docker installation',
            '2094': 'IIIF configuration and documentation',
            '2061': 'API: new version 0.4, deprecation of 0.3',
            '2087': 'API: provide more meta data',
            '2083': 'API: List of images',
            '2095': 'API: Refactor',
            '2071': 'Refactor and minor improvements'},
        'fix': {
            '2078': 'API: CSV export not working'}}],
    '7.16.1': ['2023-09-20', {
        'fix': {
            '2069': 'Broken buttons for preceding event'}}],
    '7.16.0': ['2023-09-09', {
        'feature': {
            '2022': 'Additional database export option (dump)',
            '2040': 'ARCHE import script',
            '2048': 'Import Vocabs collection',
            '2050': 'API: Add place types to LPF',
            '1981': 'Manual: API',
            '2037': 'Manual: Vocabs import',
            '2047': 'Manual: information about actor buttons at place view',
            '2028': 'Refactor and minor improvements'},
        'fix': {
            '2049': 'Link from Source to Artifact broken',
            '2051': 'Wrong direction for P9',
            '2057': 'API: proxy for rdflib'}}],
    '7.15.0': ['2023-07-22', {
        'feature': {
            '1991': 'Import controlled vocabularies via API',
            '2004': 'Visualization for type distribution',
            '2036': 'Add French language to the web user interface'}}],
    '7.14.2': ['2023-06-22', {
        'fix': {
            '2034': 'At place insert the map is not shown'}}],
    '7.14.1': ['2023-06-19', {
        'fix': {
            '2027': 'Missing checkboxes for input tables'}}],
    '7.14.0': ['2023-06-16', {
        'feature': {
            '1898': 'Update CIDOC CRM from 7.1.1 to 7.1.2',
            '2020': 'Accessibility: Tab navigation for forms',
            '2025': 'Daily Debian security updates for GitHub containers',
            '2017': 'Refactor and minor improvements'},
        'fix': {
            '1930': 'CIDOC CRM link checker: keep form values after submit',
            '2023': 'Autocomplete at Wikidata is too short'}}],
    '7.13.1': ['2023-05-09', {
        'fix': {'2014': "Former network URL isn't working anymore"}}],
    '7.13.0': ['2023-05-06', {
        'feature': {
            '1952': 'E11 Modification',
            '2005': 'Egocentric network display for entities',
            '2008': 'API: better error messages',
            '2010': 'Manual: document missing +Link button for event at place',
            '2006': 'Refactor and minor improvements'},
        'fix': {
            '2002': "API: export_database doesn't export correct json",
            '2007': 'Wrong direction for P134',
            '2012': 'GeoNames import ID not working'}}],
    '7.12.0': ['2023-04-01', {
        'feature': {
            '1753': 'Make a copy of an entry',
            '1946': 'Adding sub artifacts',
            '1993': 'Functionality to change super of subunits',
            '1975': 'Make description field wider',
            '1791': 'Forms: buttons instead of white-space string inputs',
            '1770': 'API: Adding linked.art format',
            '1987': 'API: Add centroid points of geometries',
            '1988': 'API: Depiction URL without extension',
            '1973': 'Manual: document linking artifact with places',
            '1990': 'Refactor and minor improvements',
            '1997': 'Performance: improve type views',
            '1908': 'New website layout',
            '1868': 'Mission statement'}}],
    '7.11.1': ['2023-02-20', {
        'fix': {
            '1971': 'Validation for "Inventory number" is broken'}}],
    '7.11.0': ['2023-02-19', {
        'feature': {
            '1957': 'Dates for administrative units',
            '1963': 'Show API download buttons by default',
            '1943': 'Auto rotate image',
            '1961': 'Installation via Docker',
            '1582': 'GitHub test actions',
            '1964': 'Deletion of old system logs',
            '1932': 'Manual: radiocarbon dating'},
        'fix': {
            '1968': 'Missing external reference default precision',
            '1958': 'Multiple submits at dynamic add entity function',
            '1959': 'Missing activity for production'}}],
    '7.10.0': ['2023-02-04', {
        'feature': {
            '1934': 'New creation event class',
            '1090': 'Radiocarbon Dating',
            '1866': 'Complete Bootstrap layout',
            '1921': 'Additional UI translations - Spanish and Catalan',
            '1940': 'Show disk space used by project',
            '1906': 'Unify placement of form error messages',
            '1924': 'Unify translations, add missing table translations',
            '1950': 'Improved multi select',
            '1917': 'Improved tests',
            '1918': 'Capitalization of first letter with CSS',
            '1848': 'API: fetch data from ARCHE',
            '1933': 'API: Display images without extension in URL',
            '1814': 'API: more compact API buttons in user interface',
            '1701': 'Manual: added API documentation',
            '1929': 'Manual: add database file structure',
            '1944': 'Manual: ARCHE import'},
        'fix': {
            '1922': 'Missing user interface translations'}}],
    '7.9.2': ['2023-01-09', {
        'fix': {
            '1926': 'Broken external reference system links'}}],
    '7.9.1': ['2023-01-02', {
        'fix': {
            '1919': 'Minor display issues'}}],
    '7.9.0': ['2023-01-01', {
        'feature': {
            '1882': 'Log dynamically created entities',
            '1885': 'Inverse translations for OA properties',
            '1871': 'Consolidate project file directories',
            '1778': 'Manual: adding system class information',
            '1869': 'Manual: add feature list',
            '1820': 'API: use existing GeoJSON definitions for swagger',
            '1884': 'Refactor',
            '1893': 'Code coverage for Windows'},
        'fix': {
            '1874': 'API: Outdated Swagger File',
            '1888': 'CSV data export missing data',
            '1896':
                "Map doesn't zoom in automatically if it is a polygon or "
                "linestring",
            '1899': 'Map overlay not shown on feature level',
            '1912':
                'API: search for typeID with subs logically connected with '
                'AND'}}],
    '7.8.1': ['2022-12-08', {
        'fix': {
            '1911': 'Problem when adding members to groups'}}],
    '7.8.0': ['2022-11-18', {
        'feature': {
            '1400': 'Make specific types required at data entry',
            '1647': 'Composition of artifacts and human remains',
            '1863': 'Add a place at artifacts and human remains dynamically',
            '1835': 'Improved form selection behavior',
            '1508': 'Drag and drop field for file upload',
            '1844': 'Show entities in relation type delete overview',
            '1843': 'API: remove version 0.2',
            '1873': 'API: Order entities by date',
            '1841': 'Refactor'},
        'fix': {
            '1867': 'Sort issue at first column of form field tables'}}],
    '7.7.0': ['2022-10-18', {
        'feature': {
            '1587': 'Link artifacts and human remains to places directly',
            '1541': 'Linking references to multiple subunits',
            '1641': 'Acquisition in combination with artifacts',
            '1785': 'Forms: add places dynamically',
            '1789': 'Disable site if JavaScript is disabled',
            '1790': 'Map: make intersecting polygons selectable',
            '1811': 'Checks for orphaned subunits',
            '1823': 'Show class at activity view',
            '1736': 'Keep form map data after failed backend validation',
            '1801': 'Refactor and improvements',
            '1802': 'Move CSV export functions to API',
            '1751': 'Manual: add model documentation',
            '1807': 'API: New geojson format'}}],
    '7.6.2': ['2022-09-29', {
        'fix': {
            '1822': 'Missing types at edit'}}],
    '7.6.1': ['2022-08-25', {
        'fix': {
            '1794': 'Bug when editing types connected to artifacts'}}],
    '7.6.0': ['2022-08-25', {
        'feature': {
            '1788': 'Forms: filter invalid table options',
            '1781': 'Import for bibliographies and editions',
            '1699': 'Manual: time span examples',
            '1792': 'Refactoring and improvements'},
        'fix': {
            '1793': 'Cannot create or edit entities as contributor'}}],
    '7.5.0': ['2022-08-18', {
        'feature': {
            '1637': 'Linking subunits like places, e.g. with events',
            '1752': 'Add a place column for subunits to type view',
            '1690': 'Forms: add types dynamically',
            '1761': "Forms: don't show empty type fields in forms",
            '1768': 'Forms: improved validations',
            '1734': 'Forms: refactor functions',
            '1739': 'Map: different display of shape and area polygon',
            '1758': 'Switch between different network visualisations',
            '1737': 'Improved user statistics',
            '1738': 'UI Translations',
            '1710': 'Manual: add CIDOC links for entity classes',
            '1726': 'Manual: add FAQs',
            '1782': 'API: Added show parameter to geojson format',
            '1783': 'API: added description to show parameter'},
        'fix': {
            '1759': 'Minor table layout issue',
            '1773': 'Error with type_ids with import',
            '1767': 'API: Timespans return "None" instead of null',
            '1779': 'View jumps to top if map search is used'}}],
    '7.4.0': ['2022-06-10', {
        'feature': {
            '1620': 'Natural events',
            '1108': 'Current owner of human remains',
            '1574': 'Dates with hours, minutes and seconds',
            '1633': 'Allow special characters in type names',
            '1581': 'Upgrade Bootstrap to 5',
            '1725': 'Additional step by step examples in the manual',
            '1675': 'API: 0.3 stable, 0.2 deprecated',
            '1595': 'API: Subunits for Ariadne and THANADOS',
            '1727': 'API: Additional type_by_class_view endpoint',
            '1720': 'Refactoring'},
        'fix': {
            '1722': 'Resize layout issues with some sites',
            '1723': 'Information gets deleted from map',
            '1744': 'API: Fixed bug with download and count parameter'}}],
    '7.3.0': ['2022-05-08', {
        'feature': {
            '1388': 'Allow contributor group to delete only own entries',
            '1498': 'Remove types with subs and/or linked entities',
            '1501': 'Set multiple choice types to single type',
            '1698': 'Prevent accidentally deletion of type links',
            '1700': 'Step by step examples for move events in manual',
            '1604': 'Script for database upgrades',
            '1631': 'Join database GIS tables',
            '1655': 'API: Performance improvement',
            '1691': 'API: Selecting relations to be returned',
            '1697': 'Refactor'},
        'fix': {
            '1683': 'Broken table sorting for CIDOC columns'}}],
    '7.2.0': ['2022-04-02', {
        'feature': {
            '1445': 'Anthropological sex estimation',
            '1628': 'New maps',
            '1151': 'Map marker improvements',
            '1680': 'Add new connections to the network visualization',
            '1491': 'API: CSV export for network analysis',
            '1672': 'API: External references for types in subunits endpoint',
            '1639': 'Refactor',
            '1677': 'Adding a requirements.txt for alternative installation',
            '1406': 'Update OpenAtlas Website'},
        'fix': {
            '1588': 'Map problems adding geometries after deleting geometries',
            '1594': 'NPM warnings during install'}}],
    '7.1.1': ['2022-03-04', {
        'fix': {
            '1649': 'Minor label error in model image',
            '1650': 'Obsolete database version in install SQL'}}],
    '7.1.0': ['2022-02-15', {
        'feature': {
            '1506': 'Update CIDOC CRM to 7.1.1',
            '1285': 'Improved value types display',
            '1593': 'Adding multiple aliases at once instead one at a time',
            '1629': 'Improved mail function',
            '1624': 'Minor improvements and refactor',
            '1599': 'API: Search parameter include all subtypes',
            '1600': 'API: Search for values in value types',
            '1623': 'API: Show types for view name'},
        'fix': {
            '1626':
                "API: typed_entities doesn't show types in geojson format"}}],
    '7.0.4': ['2022-02-10', {
        'fix': {
            '1616': 'Error at inserting an administrative unit'}}],
    '7.0.3': ['2022-02-02', {
        'fix': {
            '1634': 'Value type with subtype error'}}],
    '7.0.2': ['2022-01-20', {
        'fix': {
            '1632': 'Multiple flag gets lost when updating a hierarchy'}}],
    '7.0.1': ['2022-01-05', {
        'fix': {
            '1627': 'Error when creating a source from file view'}}],
    '7.0.0': ['2022-01-01', {
        'feature': {
            '1566': 'Update OpenAtlas software to Debian/bullseye',
            '1297': 'Connecting events sequentially',
            '1577': 'Show actors at places from events',
            '1615': 'Additional step by step examples in manual',
            '1549': 'API: deprecation of node and subunit functions',
            '1579': 'API: Include Swagger documentation',
            '1598': 'API: Offset Pagination',
            '1603': 'API: Specialized GeoJSON format for subunits',
            '1622': 'API: search with dates',
            '1605': 'Refactor'},
        'fix': {
            '1614': 'Custom folders in uploads causing errors'}}],
    '6.6.4': ['2021-12-23', {
        'fix': {'1621': 'Error at CSV export'}}],
    '6.6.3': ['2021-12-08', {
        'fix': {'1616': 'Error at inserting an administrative unit'}}],
    '6.6.2': ['2021-11-23', {
        'fix': {'1609': 'Problem with types'}}],
    '6.6.1': ['2021-11-20', {
        'fix': {'1607': 'Error at profile for readonly users'}}],
    '6.6.0': ['2021-11-18', {
        'feature': {
            '1500': 'Production of artifacts',
            '1563': 'OpenAtlas model to database',
            '1597': 'Join artifacts and finds',
            '1584': 'Track needed and actual database version',
            '1589': 'Additional and improved system warnings',
            '1546': 'API: New search parameter',
            '1583': 'Refactor'}}],
    '6.5.2': ['2021-11-07', {
        'fix': {'#1596:': 'Sometimes unavailable add custom type button'}}],
    '6.5.1': ['2021-10-28', {
        'fix': {'#1592:': 'Error at import when using type ids'}}],
    '6.5.0': ['2021-09-19', {
        'feature': {
            '1462': 'Current owner of artifacts',
            '1562': 'Update manual overlay',
            '1184': 'API: add additional output format RDFS',
            '1551': 'API: Relation type adaptions, adding relationDescription',
            '1561': 'Refactor'},
        'fix': {
            '1557': 'Save buttons blocked by map',
            '1580': 'Hidden error messages for reference systems',
            '1570': 'API: Wrong type signature in OpenApi'}}],
    '6.4.1': ['2021-08-11', {
        'fix': {
            '1559': 'Installation problem because of missing upload folder'}}],
    '6.4.0': ['2021-08-10', {
        'feature': {
            '1280': 'Picture Preview',
            '1492': 'Image Processing',
            '1552': 'External reference systems for sources',
            '1538': 'Focus on table filter at overview pages',
            '1531': 'Map overlay improved',
            '1523': 'Performance issues while linking pictures',
            '1558': 'Manual entry profession',
            '1536': 'Refactor',
            '1426': 'API: Display image smaller size',
            '1495': 'API: Additional Geojson output for QGIS imports',
            '1529': 'API: Increase request performance',
            '1530': 'API: Geometries endpoint for frontend map',
            '1535': 'API: Get all entities linked to an entity',
            '1537': 'API: Type entities for actor types',
            '1545': 'API: Filter entities by types'},
        'fix': {
            '1414': 'Enlarged Description Field Covers up Entry Buttons',
            '1539': 'Pagination not shown for tables sometimes',
            '1554': 'Error at value type view'}}],
    '6.3.0': ['2021-06-13', {
        'feature': {
            '1513': 'Add reference page for multiple files',
            '1520': 'Better value type display',
            '1527': 'Improved tab system',
            '1502': 'Show count of finds when entering additional',
            '1509': 'Manual - examples for use cases',
            '1512': 'Refactor',
            '1478': 'API: latest with pagination',
            '1516': 'API: implement Google JSON style',
            '1526': 'API: Refactor'},
        'fix': {
            '1515': 'API: Paging count faulty'}}],
    '6.2.1': ['2021-05-12', {
        'fix': {
            '1514': 'End dates of entities are not displayed correctly'}}],
    '6.2.0': ['2021-05-08', {
        'feature': {
            '940': 'Multiple file upload',
            '1284': 'Show image when editing a place or artifact',
            '1428': 'Configuration of frontend site name',
            '1476': 'Show/hide button for multiple reference systems',
            '1494': 'Refactor',
            '1496': 'API: Endpoints for entities of type',
            '1490': 'API: Refactor'}}],
    '6.1.0': ['2021-04-05', {
        'feature': {
            '1215': 'Time spans for types',
            '1443': 'List view for untyped entities',
            '1457': 'Public notes',
            '963': 'API: Add type of places to export',
            '1402': 'API: CSV export in API',
            '1487': 'API: Endpoint for type hierarchies',
            '1489': 'API: Geometry for artifacts'}}],
    '6.0.1': ['2021-03-15', {
        'fix': {
            '1485': 'Cannot choose multiple for custom type'}}],
    '6.0.0': ['2021-03-13', {
        'feature': {
            '1091': 'Reference systems for types',
            '1109': 'Sustainable web map services',
            '1456': 'Artifacts',
            '1187': 'Add files for artifacts',
            '1465':
                'Merge legal body to group, information carrier to artifact',
            '1461': 'Also search in date comments',
            '1398': 'Compress SQL export files',
            '1274': 'API: Automatic documentation for code',
            '1390': 'API: Swagger file in OpenAtlas repository',
            '1479': 'API: get by view name and system class',
            '1484': 'API: Add new functions',
            '1447': 'Refactor'},
        'fix': {
            '1477': 'Unable to select an entity with single quote in name',
            '1452': 'API: "type" is empty if more entities are requested',
            '1471': 'API: Url to linked places deprecated'}}],
    '5.7.2': ['2021-01-27', {
        'fix': {
            '1455': 'Network graphic error'}}],
    '5.7.1': ['2021-01-26', {
        'fix': {
            '1454': 'Error in install instructions'}}],
    '5.7.0': ['2021-01-16', {
        'feature': {
            '1292': 'External reference systems',
            '1440': 'Search with unaccented characters',
            '1386': 'API: Flask restful framework'},
        'fix': {
            '1434': 'Errors with types if named like standard types',
            '1427': 'API: Paging is broken'}}],
    '5.6.0': ['2020-11-30', {
        'feature': {
            '930': 'Wikidata API',
            '1409': 'Redesign forms',
            '1393': 'Split profile display options',
            '1395': 'Content for frontends',
            '1347': 'All icons to Font Awesome icons',
            '1379': 'Feature votes',
            '1407': 'Extend session availability (prevent CSRF token timeout)',
            '1412': 'API: Include Wikidata',
            '1350': 'API: Pagination in an extra array',
            '1375': 'API: Download result of request path',
            '1401': 'API: file access',
            '1377': 'API: IP restrictions',
            '1348': 'Refactor'},
        'fix': {
            '1383': 'Map in tab views too big',
            '1408': 'Link checker broken'}}],
    '5.5.1': ['2020-10-09', {
        'fix': {'1380': "Empty date comment is saved as 'None'"}}],
    '5.5.0': ['2020-09-26', {
        'feature': {
            '929': 'Module options',
            '999': 'Navigation for archeological subunits',
            '1189': 'User interface improvements',
            '1222': 'Usability improvement at select tables',
            '1289': 'Citation example for edition and bibliography',
            '1206': 'API: Show entities of subtypes',
            '1331': 'API: Front end queries'}}],
    '5.4.0': ['2020-09-09', {
        'feature': {
            '1317': 'Additional manual content',
            '1321': 'Import with types',
            '1255': 'API: Content Negotiation',
            '1275': 'API: parameters',
            '1299': 'API: Setting for CORS allowance in UI',
            '1318': 'API: Selective requests'},
        'fix': {
            '1306':
                'Search results: small table, missing mouse over description',
            '1308': 'Missing connection for actors created from place',
            '1319': 'Data table error in view',
            '1326': 'User table in admin is not responsive',
            '1328': 'Table layout error at check link duplicates function'}}],
    '5.3.0': ['2020-07-15', {
        'feature': {
            '1272': 'Tabs redesign',
            '1279': 'Change "Add" button label to "Link"',
            '1229': 'Show descriptions in all tables',
            '1282': 'Additional submit buttons for subunits',
            '1283': 'More detailed type display',
            '1286': 'Notifications for date field',
            '1287': 'Map tiles max zoom',
            '1276': 'Show child nodes in tree search',
            '1258': 'Manual Text for Subunits',
            '1211': 'API: CORS handler',
            '1232': 'API: Error/Exception Handling'},
        'fix': {
            '547': 'Prevent double submit',
            '1235': 'Layout issues with forms on smaller screens',
            '1278': 'Broken table list views on smaller screens',
            '1267': 'Model link checker bug',
            '1288': 'Forward upon failed form validation',
            '1291': "Data tables mouse over doesn't work if filtered",
            '1234': "API: Relation inverse doesn't work proper"}}],
    '5.2.0': ['2020-05-11', {
        'feature': {
            '1065': 'User manual in application',
            '1167': 'Settings and profile'},
        'fix': {
            '1208': 'CSV export error with BC dates',
            '1218': 'Resizeable form elements vanish below map',
            '1223': 'Visibility of Full Entries'}}],
    '5.1.1': ['2020-04-12', {
        'fix': {
            '1190': 'Tabs not shown in file view',
            '1191': 'Show/Hide date is switched'}}],
    '5.1.0': ['2020-04-11', {
        'feature': {
            '991': 'Images/Files for Types',
            '1183': 'Mouse over effect for table rows'},
        'fix': {
            '1182': 'Type view: links and redirect',
            '1188': 'Missing map in add feature view'}}],
    '5.0.0': ['2020-03-24', {
        'feature': {
            '1048': 'Bootstrap layout',
            '1050': 'API',
            '1089': 'Human Remains',
            '1136': 'Map enhancements',
            '1138': 'Display usage of CIDOC CRM classes and properties',
            '1175': 'Additional date checks',
            '1066': 'Package Manager for JavaScript Libraries'},
        'fix': {
            '1134': 'Overlay maps: not enabled if GeoNames disabled',
            '1139': 'Breadcrumbs show place twice',
            '1140': 'HTML Code is showing in description text Actions',
            '1152': "Menu item isn't marked as active in entity view"}}],
    '4.1.0': ['2020-01-30', {
        'feature': {
            '1070': 'Enhance network visualization',
            '952': 'Show subunits on map'}}],
    '4.0.0': ['2020-01-01', {
        'feature': {
            '905': 'Upgrade CIDOC CRM to 6.2.1.',
            '1049': 'Upgrade Python to 3.7',
            '1003': 'Import with dates',
            '1068': 'Place import with point coordinates',
            '1072': 'Show places of movement at the person view',
            '1079': 'Static type checking with Mypy',
            '1101': 'Disable showing default images for reference'},
        'fix': {
            '1069': 'Overlay maps: interchanged easting and northing',
            '1071': "Filter function in jsTree doesn't clear correctly",
            '1100': 'Save geometry not working'}}],
    '3.20.1': ['2019-10-13', {
        'fix': {
            '1069': 'Overlay maps: interchanged easting and northing'}}],
    '3.20.0': ['2019-10-06', {
        'feature': {
            '978': 'Image overlays for maps',
            '1038': 'Move events',
            '1060': 'New menu item "Object"',
            '1061': 'More options to link entries',
            '1058': 'SQL interface',
            '1043': 'DataTables',
            '1056': 'Additional codes for GeoNames search'}}],
    '3.19.0': ['2019-08-26', {
        'feature': {
            '928': 'GeoNames links for places',
            '1042': 'Personal notes for entities',
            '1040': 'New user group: Contributor',
            '1055': 'Add finds to overview count',
            '1044': 'Hide date form fields only if they are empty',
            '1041': 'Remove color themes',
            '1054': 'Remove Production and Destruction'}}],
    '3.18.1': ['2019-08-20', {
        'fix': {
            '1053': 'Bug at file upload with special characters'}}],
    '3.18.0': ['2019-07-07', {
        'feature': {
            '1036': 'Search for similar names',
            '1034': 'Advanced data integrity check functions',
            '1025': 'New OpenAtlas project site'}}],
    '3.17.1': ['2019-05-21', {
        'fix': {
            '1033': 'Map editing breaks upon save w/o edit'}}],
    '3.17.0': ['2019-05-13', {
        'feature': {
            '597': 'Option to display aliases in tables',
            '1026': 'Check function for duplicate links'},
        'fix': {
            '1015': "Multiple Place Add in Entity doesn't work correct",
            '1016': 'Lines cannot be deleted or edited',
            '1017': 'Lines, Areas and Shapes get sometimes deleted'}}],
    '3.16.0': ['2019-04-19', {
        'feature': {
            '994': 'Line drawing in map',
            '1011': 'Additional security features',
            '1012': 'Update GeoNames search for map'}}],
    '3.15.0': ['2019-04-04', {
        'feature': {
            '983': 'External References'},
        'fix': {
            '1010': 'Missing or misspelled map feature descriptions'}}],
    '3.14.1': ['2019-03-14', {
        'feature': {
            '997': 'Advanced date completion'},
        'fix': {
            '1000': 'Bookmarks not working',
            '987': 'Open Type in new Tab or Window'}}],
    '3.14.0': ['2019-03-12', {
        'feature': {
            '988': 'Search with date filter',
            '996': 'Better structured info tabs',
            '981': 'Documentation for dates in model'},
        'fix': {
            '995': 'Double Search Results'}}],
    '3.13.0': ['2019-02-28', {
        'feature': {
            '590': 'Search - advanced features',
            '975': 'Unit labels for value types',
            '985': 'Check for invalid dates at actor/event participation',
            '936': 'Refactor dates',
            '993': 'Refactor links'}}],
    '3.12.0': ['2018-12-31', {
        'feature': {
            '652': 'Maps update and rewrite',
            '891': 'Profile images',
            '959': 'Performance',
            '961': 'Check function for dates and circular dependencies',
            '962': 'Configurable character limit for live searches'},
        'fix': {
            '970': "Insert and Continue doesn't work with place in Chrome"}}],
    '3.11.1': ['2018-11-30', {
        'fix': {
            '964':
                'Forms: tables with pager ignoring selection after '
                'changing page'}}],
    '3.11.0': ['2018-11-24', {
        'feature': {
            '956': 'Clustering for maps',
            '949': 'Performance',
            '935': 'Remove forms from types'}}],
    '3.10.0': ['2018-11-09', {
        'feature': {
            '934': 'Import',
            '951': 'Export: additional options',
            '538': 'Move/delete types for multiple entities',
            '954': 'Documentation and links in application'},
        'fix': {
            '942':
                'Server 500 Error after wrong date input at  Actor/Person'}}],
    '3.9.0': ['2018-09-28', {
        'feature': {
            '867': 'Network visualization advanced'},
        'fix': {
            '939': 'Translation',
            '941': 'Text in brackets of subtypes disappears when edited'}}],
    '3.8.0': ['2018-08-26', {
        'feature': {
            '419': 'Export SQL',
            '915': 'Export CSV'},
        'fix': {
            '926': 'Language display bug'}}],
    '3.7.0': ['2018-07-22', {
        'feature': {
            '878': 'Enhanced admin functionality',
            '913': 'Change logo function'},
        'fix': {
            '914': 'Network view in Development Version'}}],
    '3.6.0': ['2018-06-09', {
        'feature': {
            '710': 'Value Types',
            '902': 'Insert and continue for types',
            '903': 'Check existing links function'}}],
    '3.5.0': ['2018-05-12', {
        'feature': {
            '896': 'Legal notice text option',
            '898': 'Option to send mail without login credentials',
            '901': 'Display available disk space'}}],
    '3.4.0': ['2018-04-17', {
        'feature': {
            '431': 'Sub-Units for Sites'}}],
    '3.3.0': ['2018-03-20', {
        'feature': {
            '422': 'File upload'}}],
    '3.2.0': ['2018-02-10', {
        'feature': {
            '732': 'Documentation and manual',
            '888': 'User and activity view',
            '879': 'Demo with MEDCON data'}}],
    '3.1.0': ['2018-01-18', {
        'feature': {
            '863': 'BC dates and date validation',
            '780': 'Color Schemes'}}],
    '3.0.0': ['2017-12-31', {
        'feature': {
            '877': """Python/Flask Port
            <p>
                This version includes many new features and changes.
                Some are listed below.
            </p>
            <p style="font-weight:bold">User Interface and Usability</p>
            &#8226 Performance improvements<br>
            &#8226 More possibilities to create and link entries in one go
            <br>
            &#8226 Merge of front and backend and cleaner user interface<br>
            &#8226 Advanced display and editing of source translations<br>
            &#8226 Acquisition: multiple recipients, donors and places<br>
            &#8226 Advanced type index view<br>
            &#8226 Restructured admin area<br>
            &#8226 Admin functions to check and deal with orphaned data<br>
            &#8226 Show more/less option for long descriptions
            <p style="font-weight:bold">Software and Code</p>
            &#8226 Switched main programming language to Python 3<br>
            &#8226 Switched web application framework to Flask<br>
            &#8226 Switched template engine to Jinja2<br>
            &#8226 Update of third party JavaScript libraries
            <p style="font-weight:bold">Security</p>
            &#8226 bcrypt hash algorithm for sensitive data<br>
            &#8226 CSRF protection for forms<br>
            &#8226 Adaptions for using HTTPS<br>
            &#8226 A show password option at forms"""}}],
    '2.4.0': ['2017-03-27', {
        'feature': {
            '539': 'Network graph visualisation',
            '819': 'Enable linebreaks for descriptions'}}],
    '2.3.0': ['2016-12-17', {
        'feature': {
            '764': 'Improved hierarchy overview',
            '702': 'Improved settings',
            '707': 'Improved performance',
            '494': 'Newsletter and registration mails',
            '319': 'SMTP settings in admin interface',
            '693': 'Event overview: show event dates if available',
            '569': 'Previous and next buttons',
            '768': 'Show info column in main lists'}}],
    '2.2.0': ['2016-09-11', {
        'feature': {
            '547': 'Map: multiple points and areas for Places',
            '719': 'Favicon support for current systems'}}],
    '2.1.0': ['2016-08-18', {
        'feature': {
            '643': 'Performance improvements',
            '700': 'Improved frontend',
            '703': 'Add multiple actors, events and places to source'},
        'fix': {
            '696': 'Add texts to source'}}],
    '2.0.0': ['2016-06-19', {
        'feature': {
            '428': 'Dynamic Types',
            '687': 'Remove required restriction from type fields'},
        'fix': {
            '688': 'Translation errors',
            '689': 'Show/Hide buttons'}}],
    '1.6.0': ['2016-05-04', {
        'feature': {
            '340': 'Multi user capability',
            '672': 'Add multiple sources for event/actor/place',
            '679': 'Improved credits',
            '683': 'Tooltips for form fields and profile'},
        'fix': {
            '674': 'Place error occurs during saving'}}],
    '1.5.0': ['2016-04-01', {
        'feature': {
            '564': 'Add multiple entries for relation, member and involvement',
            '586': 'Bookmarks',
            '671': 'Redmine links for changelog'}}],
    '1.4.0': ['2016-03-26', {
        'feature': {
            '528': 'jsTree views for hierarchies',
            '566': 'Enhanced profile and site settings',
            '580': 'Change menu and structure for easier access to types',
            '654': 'New map layers',
            '666': 'Added Credits'}}],
    '1.3.0': ['2016-02-28', {
        'feature': {
            '462': 'Actor - add member to group from actor view',
            '563': 'Actor - insert and continue for relations and members',
            '600': 'Update of JavaScript libraries (for jsTree)',
            '621': 'Revised and more compact schema'},
        'fix': {
            '601': 'Application is very slow on some views',
            '638': 'Names with an apostrophe in a table not selectable'}}],
    '1.2.0': ['2015-12-13', {
        'feature': {
            '499': 'Actor - place tab with map',
            '511': 'Search - advanced features'},
        'fix': {
            '547': 'Prevent double submit',
            '587': 'Support multiple email recipients'}}],
    '1.1.0': ['2015-11-09', {
        'feature': {
            '529': 'Reference - Information Carrier',
            '527': 'New user groups - manager and readonly',
            '540': 'Help and FAQ site',
            '555': 'Source - additional text type "Source Transliteration"',
            '556': 'Actor - function for member not required anymore',
            '560': 'Newsletter and show email option in profile'},
        'fix': {
            '551': 'Model - Updating type bug',
            '544': 'Map - Form data lost after map search',
            '533': 'Map - Markers outside of Map'}}],
    '1.0.0': ['2015-10-11', {
        'feature': {
            '487': 'Event - Acquisition of places',
            '508': 'Reference - Editions',
            '504': 'Option to add comments for entities in texts tab',
            '495': 'Layout - new OpenAtlas logo',
            '412': 'Layout - improved layout and color scheme',
            '525': 'Layout - overlays for tables in forms'}}],
    '0.11.0': ['2015-09-11', {
        'feature': {
            '433': 'Search functions'}}],
    '0.10.0': ['2015-09-01', {
        'feature': {
            '429': 'Actor - member of',
            '472': 'Actor - activity for event relations',
            '483': 'Actor - update for relations and involvements',
            '486': 'Place - administrative units and historical places',
            '389': 'Reference - bibliography',
            '489':
                'Layout - overwork, multiple possibilities to create and '
                'link entities',
            '421': 'CRM link checker'}}],
    '0.9.0': ['2015-07-12', {
        'feature': {
            '392': 'Event',
            '423': 'Map - advanced features',
            '474': 'Layout - new tab based layout for views'}}],
    '0.8.0': ['2015-06-18', {
        'feature': {
            '326': 'Map - search, show existing places',
            '425': 'More types'}}],
    '0.7.0': ['2015-05-29', {
        'feature': {
            '403': 'Physical things - places',
            '353': 'Maps - with Leaflet (GIS)',
            '420': 'First and last dates in list views'}}],
    '0.6.0': ['2015-05-13', {
        'feature': {
            '402': 'Begin, end, birth and death (precise and fuzzy))',
            '346': 'CRM - link checker',
            '412': 'Layout - New color scheme'},
        'fix': {
            '410': 'wrong domains for links'}}],
    '0.5.0': ['2015-04-08', {
        'feature': {
            '377': 'Hierarchical Data',
            '391': 'Time periods',
            '365': 'Actor to actor relations',
            '386': 'Filter for tables'}}],
    '0.4.0': ['2015-02-23', {
        'feature': {
            '362':
                'Document - Insert, update, delete, add texts, link with '
                'actors',
            '354': 'Alternative names',
            '360': 'New color theme'},
        'fix': {
            '357': 'wrong range link in list view properties'}}],
    '0.3.0': ['2015-02-10', {
        'feature': {
            '348': 'Actor - begin and end dates',
            '307': 'Log user CRM data manipulation'},
        'fix': {
            '344': 'tablesorter IE 11 bug'}}],
    '0.2.0': ['2015-01-18', {
        'feature': {
            '310': 'Actor - insert, update, delete, list, view',
            '337': 'CRM - new OpenAtlas shortcuts'}}],
    '0.1.0': ['2014-12-30', {
        'feature': {
            '318': 'Import definitions from CIDOC RDFs'}}],
    '0.0.1': ['2014-11-05', {
        'feature': {
            '': 'Initial version based on the Zend Base project from craws.net'
        }}]}
