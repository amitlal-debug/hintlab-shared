contract PGOMonthlyInternalVault {

    uint256 public cliffPeriod;
    uint256 public totalVested = 0;

     
    function vestedAmount() public view returns (uint256) {

        uint256 currentTime = block.timestamp;
        if (currentTime >= cliffPeriod) {
            uint256 elapsedTime = currentTime - (cliffPeriod);
            uint256 elapsedIntervals = elapsedTime / (21);
            totalVested = totalVested + (elapsedIntervals);
        }
        return totalVested;
    }
}