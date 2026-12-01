contract ESSENTIA_PE {
     
    uint256 public publicSaleEndTime = 0;

     
    function emergencyWithdraw(uint256 amountInWei) external returns (bool) {
         
        require(block.timestamp > publicSaleEndTime);

         
        require(amountInWei > 0);

        return true;
    }
}