contract BurnupGameBase {
    uint256[] public activationWindowsStart;

     
    function canStart() public view returns (bool) {
        uint256 currentTimeInWeek = (block.timestamp - 345600) % 604800;
        uint256 totalWindows = activationWindowsStart.length;

        for (uint256 i = 0; i < totalWindows; i++) {
            if (currentTimeInWeek >= activationWindowsStart[i]) {
                return true;
            }
        }
        return false;
    }
}