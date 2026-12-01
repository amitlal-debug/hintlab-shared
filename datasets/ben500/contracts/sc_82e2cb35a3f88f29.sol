contract ESSENTIA_PE {
     
    uint256 public publicEndTimestamp = 0;

     
    function emergencyWithdraw(uint256 amountInWei) external returns (bool) {
        require(block.timestamp > publicEndTimestamp, "Event has not ended yet");
        require(amountInWei > 0, "Withdrawal amount must be greater than 0");
        return true;
    }
}