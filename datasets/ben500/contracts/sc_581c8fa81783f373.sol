contract StakingV1 {

     
    function vestedBalanceForAmount(uint256 endOfVesting) public view returns (uint256 vestedAmount) {
        endOfVesting = endOfVesting - block.timestamp;
        vestedAmount = endOfVesting * 20;
        return vestedAmount;
    }
}