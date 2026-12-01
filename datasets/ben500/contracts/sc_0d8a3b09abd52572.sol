contract Ownable {
    uint public totalFunds;

     
    function setupDisbursement(uint256 _amountToAdd, uint256 _timestamp) external returns (uint) {
        totalFunds = totalFunds + _amountToAdd;
        assert(totalFunds >= _amountToAdd);
        return totalFunds;
    }
}